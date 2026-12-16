from __future__ import annotations
try:
    from scripts.operator_contract import load_operator_contract
except ImportError:
    from operator_contract import load_operator_contract
OPERATOR = load_operator_contract()


import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

from scripts import gateway_autoheal_cron as cron


def safe_restart_payload(*, result: str = 'scheduled', pid: int = 4242) -> dict:
    safe = result != 'deferred'
    # Native restart-coordinator fields, independent of the parser under test.
    counts = {
        'queueSize': 0,
        'pendingReplies': 0,
        'embeddedRuns': 0,
        'cronRuns': 0,
        'backgroundExecSessions': 0,
        'rootRequests': 0,
        'agentRuns': 0,
        'acpRuns': 0,
        'mediaRuns': 0,
    }
    blockers = []
    if not safe:
        counts['queueSize'] = 1
        blockers = [
            {
                'kind': 'queue',
                'count': 1,
                'message': '1 queued or active operation(s)',
            }
        ]
    counts['totalActive'] = sum(counts.values())
    payload = {
        'ok': True,
        'result': result,
        'message': {
            'scheduled': 'safe restart requested; gateway will restart momentarily',
            'deferred': 'safe restart requested; gateway will restart after active work drains',
            'coalesced': 'safe restart request joined an existing pending gateway restart',
        }.get(result, 'unknown restart result'),
        'preflight': {
            'safe': safe,
            'counts': counts,
            'blockers': blockers,
            'summary': 'safe to restart now' if safe else 'restart deferred',
        },
        'restart': {
            'ok': True,
            'pid': pid,
            'signal': 'SIGUSR2',
            'delayMs': 0,
            'mode': 'emit',
            'coalesced': result == 'coalesced',
            'cooldownMsApplied': 0,
            'emitHooksQueued': False,
        },
    }
    if blockers:
        payload['warnings'] = ['restart deferred']
    return payload


def safe_restart_output(*, result: str = 'scheduled', pid: int = 4242) -> str:
    return json.dumps(safe_restart_payload(result=result, pid=pid))


def gateway_status_output(pid: int) -> str:
    return json.dumps(
        {
            'service': {'runtime': {'status': 'running', 'pid': pid}},
            'port': {
                'port': 18789,
                'status': 'busy',
                'listeners': [{'pid': pid}],
            },
            'rpc': {'ok': True},
        }
    )


class GatewayAutohealCronTests(unittest.TestCase):
    def assert_report(self, text, status, body):
        header, message = text.split('\n', 1)
        self.assertTrue(header.startswith(f'**Gateway** · {status} · '), header)
        self.assertEqual(message, body + '\n')

    def test_listener_identity_rejects_supervisor_listener_split(self):
        payload = json.loads(gateway_status_output(4242))
        payload['service']['runtime']['pid'] = 9000

        self.assertIsNone(cron.gateway_listener_pid(json.dumps(payload)))

    def test_missing_openclaw_bin_reports_runtime_prereq_missing(self):
        with mock.patch.object(cron, 'resolve_openclaw_bin', return_value=None):
            buf, details = io.StringIO(), io.StringIO()
            with redirect_stdout(buf), redirect_stderr(details):
                rc = cron.main()

        self.assertEqual(rc, 1)
        self.assertTrue(buf.getvalue().startswith('**Gateway** · Attention · '))
        self.assertEqual(buf.getvalue().splitlines()[1], 'The health check could not find the OpenClaw command.')
        self.assertEqual(json.loads(details.getvalue())['result'], 'runtime_prereq_missing')
        self.assertIn('configured OpenClaw executable is unavailable', details.getvalue())
        self.assertIn((str(OPERATOR.require_path('paths.openclaw_cli'))), details.getvalue())

    def test_healthy_main_is_quiet_and_never_requests_restart(self):
        with mock.patch.object(cron, 'resolve_openclaw_bin', return_value='/fixture/openclaw'), \
             mock.patch.object(cron, 'probe_health', return_value=cron.HealthResult(True, 'healthy')), \
             mock.patch.object(cron, 'request_safe_restart') as restart, \
             mock.patch.object(cron, 'observe_replacement') as observe:
            buf, details = io.StringIO(), io.StringIO()
            with redirect_stdout(buf), redirect_stderr(details):
                self.assertEqual(cron.main(), 0)
        self.assert_report(buf.getvalue(), 'OK', 'The gateway is responding normally.')
        self.assertEqual(details.getvalue(), '')
        restart.assert_not_called()
        observe.assert_not_called()

    def test_probe_health_accepts_status_deep_fallback(self):
        run_results = [
            (0, 'Gateway probe incomplete'),
            (0, 'Gateway service      │ LaunchAgent installed · loaded · running\nHealth\n│ Gateway  │ reachable │ 26ms'),
        ]
        with mock.patch.object(cron, 'probe_readyz', return_value=cron.HealthResult(False, 'readyz_failed=fixture')), \
             mock.patch.object(cron, 'run', side_effect=run_results):
            check = cron.probe_health((str(OPERATOR.require_path('paths.openclaw_cli'))))

        self.assertTrue(check.healthy)
        self.assertIn('status_deep_ok=', check.detail)

    def test_probe_health_accepts_readyz_without_cli_calls(self):
        with mock.patch.object(cron, 'probe_readyz', return_value=cron.HealthResult(True, 'readyz_ok=true')), \
             mock.patch.object(cron, 'run') as runner:
            check = cron.probe_health((str(OPERATOR.require_path('paths.openclaw_cli'))))

        self.assertTrue(check.healthy)
        self.assertEqual(check.detail, 'readyz_ok=true')
        runner.assert_not_called()

    def test_rpc_fallback_preserves_failed_readiness_components_in_report(self):
        details = {"ready": False, "failing": ["whatsapp", "worker"], "degraded": ["discord"]}
        error = cron.urllib.error.HTTPError(cron.READYZ_URL, 503, 'Unavailable', {}, io.BytesIO(json.dumps(details).encode()))
        with mock.patch.object(cron, 'resolve_openclaw_bin', return_value='/fixture/openclaw'), \
             mock.patch.object(cron.urllib.request, 'urlopen', side_effect=error), \
             mock.patch.object(cron, 'run', return_value=(0, 'Runtime: running\nRPC probe: ok')) as cli, \
             mock.patch.object(cron, 'request_safe_restart') as restart, redirect_stdout(io.StringIO()) as output:
            self.assertEqual(cron.main(), 0)
        self.assert_report(output.getvalue(), 'Attention', 'Unavailable: whatsapp, worker. Degraded: discord.')
        cli.assert_called_once()
        restart.assert_not_called()

    def test_ready_gateway_can_report_a_degraded_component_without_fallback(self):
        response = io.BytesIO(b'{"ready":true,"failing":[],"degraded":["discord"]}')
        with mock.patch.object(cron.urllib.request, 'urlopen', return_value=response), mock.patch.object(cron, 'run') as cli:
            check = cron.probe_health('/fixture/openclaw')
        self.assertTrue(check.healthy)
        self.assertEqual(check.readiness_note, 'Degraded: discord.')
        cli.assert_not_called()

    def test_deep_fallback_after_malformed_readiness_reports_its_unknown_status(self):
        with mock.patch.object(cron.urllib.request, 'urlopen', return_value=io.BytesIO(b'not-json')), \
             mock.patch.object(cron, 'run', side_effect=[(1, ''), (0, 'Gateway service running. Health: reachable')]):
            check = cron.probe_health('/fixture/openclaw')
        self.assertTrue(check.healthy)
        self.assertEqual(check.readiness_note, 'Readiness could not be verified.')

    def test_confirmed_replacement_keeps_remaining_component_failure_in_report(self):
        error = cron.urllib.error.HTTPError(cron.READYZ_URL, 503, 'Unavailable', {},
                                           io.BytesIO(b'{"ready":false,"failing":["whatsapp"]}'))
        replies = [(1, 'down'), (1, 'down'), (0, gateway_status_output(4343)), (0, 'Runtime: running\nRPC probe: ok')]
        with mock.patch.object(cron, 'resolve_openclaw_bin', return_value='/fixture/openclaw'), \
             mock.patch.object(cron.urllib.request, 'urlopen', side_effect=[OSError('down'), error]), \
             mock.patch.object(cron, 'run', side_effect=replies), \
             mock.patch.object(cron, 'request_safe_restart',
                               return_value=(0, '', {'requestAccepted': True, 'targetPid': 4242})), \
             redirect_stdout(io.StringIO()) as output:
            self.assertEqual(cron.main(), 0)
        self.assert_report(output.getvalue(), 'Attention', 'The gateway is responding again after a restart. Unavailable: whatsapp.')

    def test_run_returns_bounded_timeout_without_retry(self):
        with mock.patch.object(
            cron.subprocess,
            'run',
            side_effect=cron.subprocess.TimeoutExpired(
                cmd=['openclaw', 'gateway', 'status'],
                timeout=cron.COMMAND_TIMEOUT_SECONDS,
            ),
        ) as runner:
            rc, output = cron.run(['openclaw', 'gateway', 'status'])

        self.assertEqual(rc, 124)
        self.assertIn('TimeoutExpired after 60s', output)
        self.assertEqual(runner.call_count, 1)

    def test_safe_restart_accepts_exact_scheduled_deferred_and_coalesced_contracts(self):
        for result in ('scheduled', 'deferred', 'coalesced'):
            with self.subTest(result=result), mock.patch.object(
                cron,
                'run',
                return_value=(0, safe_restart_output(result=result)),
            ):
                rc, _output, request = cron.request_safe_restart('/opt/openclaw')

            self.assertEqual(rc, 0)
            self.assertTrue(request['requestAccepted'])
            self.assertEqual(request['requestStatus'], result)
            self.assertEqual(request['targetPid'], 4242)

    def test_stable_preflight_tracks_every_session_blocker_and_accepts_coalescing(self):
        additions = {
            'sessionAdmissions': 'session-admission',
            'sessionMutations': 'session-mutation',
            'chatRuns': 'chat-run',
            'queuedTurns': 'queued-turn',
            'terminalPersistence': 'terminal-persistence',
            'terminalSessions': 'terminal-session',
        }
        for field, kind in additions.items():
            for result in ('deferred', 'coalesced'):
                with self.subTest(field=field, result=result):
                    payload = safe_restart_payload(result='deferred')
                    payload['result'] = result
                    payload['restart']['coalesced'] = result == 'coalesced'
                    preflight = payload['preflight']
                    preflight['counts'].update(dict.fromkeys(additions, 0))
                    preflight['counts'].update(queueSize=0, totalActive=2)
                    preflight['counts'][field] = 2
                    preflight['blockers'] = [{'kind': kind, 'count': 2, 'message': 'two active'}]
                    with mock.patch.object(cron, 'run', return_value=(0, json.dumps(payload))):
                        _, _, request = cron.request_safe_restart('/opt/openclaw')
                    self.assertTrue(request['requestAccepted'])

    def test_restart_rejects_partial_stable_signature_and_misattributed_blockers(self):
        for variant in ('partial', 'unknown', 'wrong-kind', 'wrong-count', 'duplicate'):
            with self.subTest(variant=variant):
                payload = safe_restart_payload(result='deferred')
                counts = payload['preflight']['counts']
                blockers = payload['preflight']['blockers']
                if variant == 'partial':
                    counts['chatRuns'] = 0
                elif variant == 'unknown':
                    counts['futureWork'] = 0
                elif variant == 'wrong-kind':
                    blockers[0]['kind'] = 'reply'
                elif variant == 'wrong-count':
                    blockers[0]['count'] = 2
                else:
                    blockers.append(dict(blockers[0]))
                with mock.patch.object(cron, 'run', return_value=(0, json.dumps(payload))):
                    _, _, request = cron.request_safe_restart('/opt/openclaw')
                self.assertFalse(request['requestAccepted'])

    def test_safe_restart_rejects_inconsistent_or_incomplete_acknowledgements(self):
        scheduled_coalesced = safe_restart_payload(result='scheduled')
        scheduled_coalesced['restart']['coalesced'] = True
        coalesced_not_marked = safe_restart_payload(result='coalesced')
        coalesced_not_marked['restart']['coalesced'] = False
        missing_counts = safe_restart_payload(result='scheduled')
        del missing_counts['preflight']['counts']
        malformed_restart = safe_restart_payload(result='scheduled')
        malformed_restart['restart'] = 'not-an-object'
        windows_supervisor_mode = safe_restart_payload(result='scheduled')
        windows_supervisor_mode['restart']['mode'] = 'supervisor'

        for payload in (
            scheduled_coalesced,
            coalesced_not_marked,
            missing_counts,
            malformed_restart,
            windows_supervisor_mode,
        ):
            with self.subTest(payload=payload), mock.patch.object(
                cron,
                'run',
                return_value=(0, json.dumps(payload)),
            ):
                _rc, _output, request = cron.request_safe_restart('/opt/openclaw')

            self.assertFalse(request['requestAccepted'])

    def test_main_recovers_after_restart_when_postcheck_healthy(self):
        restart_output = safe_restart_output(pid=4242)
        with mock.patch.object(cron, 'resolve_openclaw_bin', return_value=(str(OPERATOR.require_path('paths.openclaw_cli')))), \
             mock.patch.object(cron, 'probe_health', return_value=cron.HealthResult(False, 'gateway_status_rc=1')), \
             mock.patch.object(cron, 'observe_replacement', return_value=cron.HealthResult(True, 'replacement_pid=4343; readyz_ok=true')) as observer, \
             mock.patch.object(cron, 'run', return_value=(0, restart_output)) as runner:
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = cron.main()

        self.assertEqual(rc, 0)
        self.assertTrue(buf.getvalue().startswith('**Gateway** · Back to normal · '))
        self.assertEqual(buf.getvalue().splitlines()[1], 'The gateway is responding again after a restart.')
        runner.assert_called_once_with(
            [
                (str(OPERATOR.require_path('paths.openclaw_cli'))),
                'gateway',
                'restart',
                '--json',
                '--safe',
            ]
        )
        observer.assert_called_once_with(
            (str(OPERATOR.require_path('paths.openclaw_cli'))),
            previous_pid=4242,
        )

    def test_main_rejects_ambiguous_restart_acknowledgement_without_retry(self):
        with mock.patch.object(cron, 'resolve_openclaw_bin', return_value=(str(OPERATOR.require_path('paths.openclaw_cli')))), \
             mock.patch.object(cron, 'probe_health', side_effect=[cron.HealthResult(False, 'gateway_status_rc=1'), cron.HealthResult(False, 'still unhealthy')]), \
             mock.patch.object(cron, 'run', return_value=(0, '{"ok":true}')) as runner:
            buf, details = io.StringIO(), io.StringIO()
            with redirect_stdout(buf), redirect_stderr(details):
                rc = cron.main()

        self.assertEqual(rc, 1)
        self.assert_report(buf.getvalue(), 'Attention', 'The gateway failed its health check and recovery could not be confirmed.')
        self.assertIn('restart_request_accepted=false', details.getvalue())
        self.assertEqual(runner.call_count, 1)

    def test_main_does_not_treat_request_acknowledgement_as_completed_recovery(self):
        with mock.patch.object(cron, 'resolve_openclaw_bin', return_value=(str(OPERATOR.require_path('paths.openclaw_cli')))), \
             mock.patch.object(cron, 'probe_health', return_value=cron.HealthResult(False, 'gateway_status_rc=1')), \
             mock.patch.object(cron, 'run', return_value=(0, safe_restart_output(result='deferred', pid=4242))), \
             mock.patch.object(
                 cron,
                 'observe_replacement',
                 return_value=cron.HealthResult(False, 'restart request acknowledged but gateway pid remains 4242'),
             ) as observer:
            buf, details = io.StringIO(), io.StringIO()
            with redirect_stdout(buf), redirect_stderr(details):
                rc = cron.main()

        self.assertEqual(rc, 1)
        self.assert_report(buf.getvalue(), 'Attention', 'The gateway failed its health check and recovery could not be confirmed.')
        self.assertIn('restart_request_accepted=true', details.getvalue())
        self.assertIn('restart_request_status=deferred', details.getvalue())
        self.assertIn('gateway pid remains 4242', details.getvalue())
        observer.assert_called_once()

    def test_observe_replacement_rejects_health_from_the_old_gateway_pid(self):
        with mock.patch.object(cron, 'run', return_value=(0, gateway_status_output(4242))), \
             mock.patch.object(cron, 'probe_health') as health, \
             mock.patch.object(cron.time, 'monotonic', side_effect=[0.0, 0.0, 421.0]), \
             mock.patch.object(cron.time, 'sleep') as sleeper:
            check = cron.observe_replacement(
                (str(OPERATOR.require_path('paths.openclaw_cli'))),
                previous_pid=4242,
            )

        self.assertFalse(check.healthy)
        self.assertIn('gateway pid remains 4242', check.detail)
        health.assert_not_called()
        sleeper.assert_not_called()

    def test_observe_replacement_requires_new_direct_launchd_pid_and_health(self):
        with mock.patch.object(cron, 'run', return_value=(0, gateway_status_output(4343))) as runner, \
             mock.patch.object(cron, 'probe_health', return_value=cron.HealthResult(True, 'readyz_ok=true')) as health, \
             mock.patch.object(cron.time, 'monotonic', return_value=0.0):
            check = cron.observe_replacement(
                (str(OPERATOR.require_path('paths.openclaw_cli'))),
                previous_pid=4242,
            )

        self.assertTrue(check.healthy)
        self.assertEqual(check.detail, 'replacement_pid=4343; readyz_ok=true')
        runner.assert_called_once_with(
            [(str(OPERATOR.require_path('paths.openclaw_cli'))), 'gateway', 'status', '--json'],
            timeout_seconds=cron.COMMAND_TIMEOUT_SECONDS,
        )
        health.assert_called_once_with(
            (str(OPERATOR.require_path('paths.openclaw_cli'))),
            deadline=cron.RESTART_OBSERVE_TIMEOUT_SECONDS,
        )

    def test_observe_replacement_caps_nested_health_probe_at_absolute_deadline(self):
        clock = {'now': 0.0}
        run_calls = []

        def monotonic():
            return clock['now']

        def bounded_run(command, *, timeout_seconds):
            self.assertGreater(timeout_seconds, 0)
            self.assertLessEqual(clock['now'] + timeout_seconds, 5.0)
            run_calls.append((command, timeout_seconds))
            clock['now'] += 4.5
            return 0, gateway_status_output(4343)

        def bounded_readyz(_url=cron.READYZ_URL, *, timeout_seconds):
            self.assertGreater(timeout_seconds, 0)
            self.assertLessEqual(clock['now'] + timeout_seconds, 5.0)
            clock['now'] += timeout_seconds
            return cron.HealthResult(False, 'readyz_failed=TimeoutError', 'Readiness could not be verified.')

        with mock.patch.object(cron, 'run', side_effect=bounded_run), \
             mock.patch.object(cron, 'probe_readyz', side_effect=bounded_readyz), \
             mock.patch.object(cron.time, 'monotonic', side_effect=monotonic), \
             mock.patch.object(cron.time, 'sleep') as sleeper:
            check = cron.observe_replacement(
                (str(OPERATOR.require_path('paths.openclaw_cli'))),
                previous_pid=4242,
                timeout_seconds=5,
            )

        self.assertFalse(check.healthy)
        self.assertEqual(clock['now'], 5.0)
        self.assertIn('health_probe_deadline_exhausted', check.detail)
        self.assertEqual(len(run_calls), 1)
        sleeper.assert_not_called()

    def test_observe_replacement_caps_poll_sleep_at_absolute_deadline(self):
        clock = {'now': 0.0}

        def monotonic():
            return clock['now']

        def bounded_run(_command, *, timeout_seconds):
            self.assertEqual(timeout_seconds, 1.25)
            clock['now'] += 1.0
            return 0, gateway_status_output(4242)

        def bounded_sleep(seconds):
            self.assertEqual(seconds, 0.25)
            self.assertLessEqual(clock['now'] + seconds, 1.25)
            clock['now'] += seconds

        with mock.patch.object(cron, 'run', side_effect=bounded_run) as runner, \
             mock.patch.object(cron, 'probe_health') as health, \
             mock.patch.object(cron.time, 'monotonic', side_effect=monotonic), \
             mock.patch.object(cron.time, 'sleep', side_effect=bounded_sleep) as sleeper:
            check = cron.observe_replacement(
                (str(OPERATOR.require_path('paths.openclaw_cli'))),
                previous_pid=4242,
                timeout_seconds=1.25,
            )

        self.assertFalse(check.healthy)
        self.assertEqual(clock['now'], 1.25)
        self.assertIn('gateway pid remains 4242', check.detail)
        self.assertEqual(runner.call_count, 1)
        health.assert_not_called()
        sleeper.assert_called_once_with(0.25)

    def test_gateway_listener_pid_rejects_any_listener_without_valid_pid(self):
        payload = json.loads(gateway_status_output(4343))
        payload['port']['listeners'].append({'address': '127.0.0.1:18789'})
        self.assertIsNone(cron.gateway_listener_pid(json.dumps(payload)))

    def test_real_supervisor_delivers_outcomes_and_retains_failure_details_privately(self):
        source_root = Path(__file__).resolve().parents[1]
        cases = [
            ('healthy', True, False, None, 0, 'The gateway is responding normally.'),
            ('recovered', False, True, None, 0,
             'The gateway is responding again after a restart.'),
            ('unverified', False, False, None, 1,
             'The gateway failed its health check and recovery could not be confirmed.'),
            ('request-failed', False, False, 'private-fixture-request-failure', 1,
             'The gateway stopped responding and the restart request could not be confirmed.'),
        ]
        for name, healthy, recovered, request_error, expected_code, expected_message in cases:
            with self.subTest(name=name), tempfile.TemporaryDirectory(prefix='autoheal-reporting-') as raw:
                root = Path(raw)
                launcher = root / 'fixture_autoheal.py'
                launcher.write_text(
                    "import sys\nfrom unittest import mock\n"
                    + 'sys.path.insert(0, ' + repr(str(source_root)) + ')\n'
                    + 'from scripts import gateway_autoheal_cron as cron\n'
                    + "with mock.patch.object(cron, 'resolve_openclaw_bin', return_value='/fixture/openclaw'), "
                    + "mock.patch.object(cron, 'probe_health', return_value="
                    + "cron.HealthResult" + repr((healthy, 'private-fixture-precheck')) + '), '
                    + "mock.patch.object(cron, 'request_safe_restart', "
                    + ('side_effect=RuntimeError(' + repr(request_error) + ')' if request_error else
                       'return_value=' + repr((0, 'private-fixture-restart', {
                           'requestAccepted': True, 'targetPid': 4242, 'requestStatus': 'deferred',
                       }))) + ') as restart, '
                    + "mock.patch.object(cron, 'observe_replacement', return_value="
                    + "cron.HealthResult" + repr((recovered, 'private-fixture-postcheck')) + ') as observe:\n'
                      '    result = cron.main()\n'
                    + '    assert restart.call_count == ' + str(0 if healthy else 1) + '\n'
                    + '    assert observe.call_count == ' + str(0 if healthy or request_error else 1) + '\n'
                      '    raise SystemExit(result)\n'
                )
                completed = subprocess.run([
                    sys.executable, str(source_root / 'scripts/cron_python_entrypoint.py'),
                    '--receipt-dir', str(root / 'receipts'), '--script', str(launcher),
                    '--what', cron.WHAT, '--cwd', str(root),
                ], capture_output=True, text=True, check=False)
                self.assertEqual(completed.returncode, expected_code, completed.stderr)
                self.assert_report(completed.stdout, 'Attention' if expected_code else 'Back to normal' if recovered else 'OK', expected_message)
                self.assertEqual(completed.stderr, '')
                receipt_path = next((root / 'receipts').glob('*.json'))
                receipt = json.loads(receipt_path.read_text())
                self.assertEqual(receipt['child']['exit_code'], expected_code)
                self.assertEqual(receipt_path.stat().st_mode & 0o777, 0o600)
                private_stderr = receipt['process_output']['stderr']
                self.assertEqual(private_stderr['present'], expected_code != 0)
                if expected_code:
                    self.assertIn('private-fixture-', private_stderr['content_redacted'])


if __name__ == '__main__':
    unittest.main()
