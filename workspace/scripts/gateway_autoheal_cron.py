#!/usr/bin/env python3
from __future__ import annotations

try:
    from .scheduled_report import ATTENTION, RECOVERED, scheduled_report
except ImportError:
    from scheduled_report import ATTENTION, RECOVERED, scheduled_report

try:
    from .operator_contract import load_operator_contract
except ImportError:
    from operator_contract import load_operator_contract
OPERATOR = load_operator_contract()


import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from typing import Any, NamedTuple

try:
    from openclaw_cli_common import build_openclaw_env, resolve_openclaw_bin
except ModuleNotFoundError:
    from scripts.openclaw_cli_common import build_openclaw_env, resolve_openclaw_bin

WHAT = 'check gateway health and auto-restart only when unhealthy'
RESTART_TAIL = ('gateway', 'restart', '--json', '--safe')
READYZ_URL = OPERATOR.require_string('runtime.readyz_url')
READYZ_TIMEOUT_SECONDS = 10
COMMAND_TIMEOUT_SECONDS = 60
# An accepted deferral may outlast this observation; only a new healthy listener proves recovery.
RESTART_OBSERVE_TIMEOUT_SECONDS = 420
RESTART_OBSERVE_POLL_SECONDS = 1
SAFE_RESTART_RESULTS = frozenset({'scheduled', 'deferred', 'coalesced'})
# Serving and stable expose complete preflight shapes. An unrecognized shape
# cannot establish that the CLI and this reader agree about active work.
LEGACY_RESTART_BLOCKERS = {
    'queueSize': 'queue',
    'pendingReplies': 'reply',
    'embeddedRuns': 'embedded-run',
    'cronRuns': 'cron-run',
    'backgroundExecSessions': 'background-exec',
    'rootRequests': 'root-request',
    'agentRuns': 'agent-run',
    'acpRuns': 'acp-run',
    'mediaRuns': 'media-generation',
}
STABLE_RESTART_BLOCKERS = {
    **LEGACY_RESTART_BLOCKERS,
    'sessionAdmissions': 'session-admission',
    'sessionMutations': 'session-mutation',
    'chatRuns': 'chat-run',
    'queuedTurns': 'queued-turn',
    'terminalPersistence': 'terminal-persistence',
    'terminalSessions': 'terminal-session',
}


def valid_restart_work(counts: object, blockers: object) -> bool:
    if not isinstance(counts, dict) or not isinstance(blockers, list):
        return False
    fields = counts.keys() - {'totalActive'}
    if fields == LEGACY_RESTART_BLOCKERS.keys():
        kinds = LEGACY_RESTART_BLOCKERS
    elif fields == STABLE_RESTART_BLOCKERS.keys():
        kinds = STABLE_RESTART_BLOCKERS
    else:
        return False
    if any(type(count) is not int or count < 0 for count in counts.values()):
        return False
    expected = {kind: counts[field] for field, kind in kinds.items() if counts[field]}
    if counts.get('totalActive') != sum(expected.values()) or len(blockers) != len(expected):
        return False
    for blocker in blockers:
        if not isinstance(blocker, dict):
            return False
        kind, count, message = blocker.get('kind'), blocker.get('count'), blocker.get('message')
        if not isinstance(kind, str) or type(count) is not int or expected.pop(kind, None) != count:
            return False
        if not isinstance(message, str) or not message.strip():
            return False
    return True


def trim(text: str, limit: int = 220) -> str:
    text = ' '.join((text or '').split())
    return text[:limit] if len(text) > limit else text


def run(
    cmd: list[str],
    *,
    timeout_seconds: float = COMMAND_TIMEOUT_SECONDS,
) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=False,
            env=build_openclaw_env(),
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired as exc:
        return 124, 'TimeoutExpired after {}s: {}'.format(
            timeout_seconds,
            ' '.join(cmd),
        )
    output = '\n'.join(part for part in [(proc.stdout or '').strip(), (proc.stderr or '').strip()] if part).strip()
    return proc.returncode, output


def timeout_within_deadline(
    deadline: float | None,
    maximum_seconds: float,
) -> float | None:
    if deadline is None:
        return maximum_seconds
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        return None
    return min(maximum_seconds, remaining)


def parse_json_output(value: str) -> dict[str, Any] | None:
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError:
        parsed = None
    if isinstance(parsed, dict):
        return parsed
    for line in reversed(value.splitlines()):
        try:
            parsed = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            return parsed
    return None


def request_safe_restart(
    openclaw_bin: str,
) -> tuple[int, str, dict[str, Any]]:
    argv = [openclaw_bin, *RESTART_TAIL]
    restart_rc, restart_out = run(argv)
    parsed = parse_json_output(restart_out)
    result = parsed.get('result') if isinstance(parsed, dict) else None
    message = parsed.get('message') if isinstance(parsed, dict) else None
    warnings = parsed.get('warnings') if isinstance(parsed, dict) else None
    preflight = parsed.get('preflight') if isinstance(parsed, dict) else None
    restart = parsed.get('restart') if isinstance(parsed, dict) else None
    target_pid = restart.get('pid') if isinstance(restart, dict) else None
    counts = preflight.get('counts') if isinstance(preflight, dict) else None
    blockers = preflight.get('blockers') if isinstance(preflight, dict) else None
    preflight_safe = preflight.get('safe') if isinstance(preflight, dict) else None
    preflight_consistent = (
        valid_restart_work(counts, blockers)
        and isinstance(preflight_safe, bool)
        and preflight_safe is (counts.get('totalActive') == 0)
        and preflight_safe is (len(blockers) == 0)
        and (result != 'scheduled' or preflight_safe is True)
        and (result != 'deferred' or preflight_safe is False)
    )
    restart_coalesced = restart.get('coalesced') if isinstance(restart, dict) else None
    restart_consistent = (
        isinstance(restart, dict)
        and restart.get('ok') is True
        and isinstance(target_pid, int)
        and not isinstance(target_pid, bool)
        and target_pid > 0
        and restart.get('signal') == 'SIGUSR2'
        and restart.get('mode') in {'emit', 'signal'}
        and isinstance(restart_coalesced, bool)
        and restart_coalesced is (result == 'coalesced')
        and isinstance(restart.get('delayMs'), int)
        and not isinstance(restart.get('delayMs'), bool)
        and restart.get('delayMs') >= 0
        and isinstance(restart.get('cooldownMsApplied'), int)
        and not isinstance(restart.get('cooldownMsApplied'), bool)
        and restart.get('cooldownMsApplied') >= 0
        and isinstance(restart.get('emitHooksQueued'), bool)
    )
    request_accepted = (
        restart_rc == 0
        and isinstance(parsed, dict)
        and parsed.get('ok') is True
        and result in SAFE_RESTART_RESULTS
        and isinstance(message, str)
        and bool(message.strip())
        and (
            warnings is None
            or (
                isinstance(warnings, list)
                and all(isinstance(warning, str) and warning.strip() for warning in warnings)
            )
        )
        and isinstance(preflight, dict)
        and isinstance(preflight.get('summary'), str)
        and bool(preflight.get('summary').strip())
        and preflight_consistent
        and restart_consistent
    )
    request = {
        'requestStatus': result,
        'targetPid': target_pid,
        'requestAccepted': request_accepted,
    }
    return restart_rc, restart_out, request


def gateway_listener_pid(status_output: str) -> int | None:
    parsed = parse_json_output(status_output)
    service = parsed.get('service') if isinstance(parsed, dict) else None
    runtime = service.get('runtime') if isinstance(service, dict) else None
    launchd_pid = runtime.get('pid') if isinstance(runtime, dict) else None
    port = parsed.get('port') if isinstance(parsed, dict) else None
    if (
        not isinstance(launchd_pid, int)
        or isinstance(launchd_pid, bool)
        or launchd_pid <= 0
        or not isinstance(port, dict)
        or port.get('port') != OPERATOR.require_int('runtime.gateway_port')
    ):
        return None
    listeners = port.get('listeners')
    if not isinstance(listeners, list) or not listeners:
        return None
    pids: set[int] = set()
    for item in listeners:
        if not isinstance(item, dict):
            return None
        pid = item.get('pid')
        if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
            return None
        pids.add(pid)
    if len(pids) != 1 or launchd_pid not in pids:
        return None
    return launchd_pid


class HealthResult(NamedTuple):
    healthy: bool
    detail: str
    readiness_note: str = ''


def observe_replacement(
    openclaw_bin: str,
    *,
    previous_pid: int,
    timeout_seconds: int = RESTART_OBSERVE_TIMEOUT_SECONDS,
) -> HealthResult:
    deadline = time.monotonic() + timeout_seconds
    last_summary = 'replacement gateway was not observed'
    while True:
        status_timeout = timeout_within_deadline(deadline, COMMAND_TIMEOUT_SECONDS)
        if status_timeout is None:
            return HealthResult(False, last_summary)
        status_rc, status_out = run(
            [openclaw_bin, 'gateway', 'status', '--json'],
            timeout_seconds=status_timeout,
        )
        listener_pid = gateway_listener_pid(status_out) if status_rc == 0 else None
        if listener_pid is not None and listener_pid != previous_pid:
            check = probe_health(openclaw_bin, deadline=deadline)
            last_summary = f'replacement_pid={listener_pid}; {check.detail}'
            if check.healthy:
                return check._replace(detail=last_summary)
        elif listener_pid == previous_pid:
            last_summary = f'restart request acknowledged but gateway pid remains {previous_pid}'
        else:
            last_summary = 'gateway listener identity unavailable after restart request'
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return HealthResult(False, last_summary)
        time.sleep(min(RESTART_OBSERVE_POLL_SECONDS, remaining))


def gateway_status_healthy(status_output: str) -> bool:
    text = status_output.lower()
    return 'rpc probe: ok' in text and ('runtime: running' in text or 'state active' in text)


def deep_status_healthy(status_output: str) -> bool:
    text = status_output.lower()
    return 'gateway service' in text and 'running' in text and 'health' in text and 'reachable' in text


def component_names(items: Any) -> str:
    if not isinstance(items, list):
        return ''
    for item in items:
        if not isinstance(item, str) or not item or not item.isascii() or not all(
            char.isalnum() or char in '-_.' for char in item
        ):
            return ''
    return ', '.join(dict.fromkeys(items))


def probe_readyz(
    url: str = READYZ_URL,
    *,
    timeout_seconds: float = READYZ_TIMEOUT_SECONDS,
) -> HealthResult:
    try:
        try:
            response = urllib.request.urlopen(url, timeout=timeout_seconds)
        except urllib.error.HTTPError as error:
            # The gateway returns its readiness report in the body of a 503.
            response = error
        with response:
            status = getattr(response, 'status', 200)
            payload = json.loads(response.read().decode('utf-8'))
    except (OSError, UnicodeError, json.JSONDecodeError, urllib.error.URLError) as exc:
        return HealthResult(False, f'readyz_failed={type(exc).__name__}:{trim(str(exc))}',
                            'Readiness could not be verified.')
    failing = payload.get('failing') if isinstance(payload, dict) else None
    degraded = payload.get('degraded', []) if isinstance(payload, dict) else []
    degraded_note = ''
    if degraded:
        names = component_names(degraded)
        degraded_note = f'Degraded: {names}.' if names else 'Readiness reports degraded service.'
    healthy = (
        status == 200
        and isinstance(payload, dict)
        and payload.get('ready') is True
        and isinstance(failing, list)
        and not failing
    )
    if healthy:
        return HealthResult(True, 'readyz_ok=true', degraded_note)
    detail = f'readyz_unhealthy=status_{status} payload_{trim(json.dumps(payload, sort_keys=True))}'
    if isinstance(payload, dict) and payload.get('ready') is False:
        names = component_names(failing)
        note = f'Unavailable: {names}.' if names else 'Readiness reports that the gateway is unavailable.'
        if degraded_note:
            note += ' ' + degraded_note
    else:
        note = 'Readiness could not be verified.'
    return HealthResult(False, detail, note)


def probe_health(
    openclaw_bin: str,
    *,
    deadline: float | None = None,
) -> HealthResult:
    details: list[str] = []
    readyz_timeout = timeout_within_deadline(deadline, READYZ_TIMEOUT_SECONDS)
    if readyz_timeout is None:
        return HealthResult(False, 'health_probe_deadline_exhausted')
    readiness = probe_readyz(timeout_seconds=readyz_timeout)
    if readiness.healthy:
        return readiness
    details.append(readiness.detail)

    status_timeout = timeout_within_deadline(deadline, COMMAND_TIMEOUT_SECONDS)
    if status_timeout is None:
        details.append('health_probe_deadline_exhausted')
        return HealthResult(False, '; '.join(details))
    status_rc, status_out = run(
        [openclaw_bin, 'gateway', 'status'],
        timeout_seconds=status_timeout,
    )
    if status_rc == 0 and gateway_status_healthy(status_out):
        return HealthResult(True, f'{readiness.detail}; gateway_status_ok={trim(status_out)}', readiness.readiness_note)
    if status_rc != 0:
        details.append(f'gateway_status_rc={status_rc}')
    if status_out:
        details.append(trim(status_out))

    deep_timeout = timeout_within_deadline(deadline, COMMAND_TIMEOUT_SECONDS)
    if deep_timeout is None:
        details.append('health_probe_deadline_exhausted')
        return HealthResult(False, '; '.join(details))
    deep_rc, deep_out = run(
        [openclaw_bin, 'status', '--deep'],
        timeout_seconds=deep_timeout,
    )
    if deep_rc == 0 and deep_status_healthy(deep_out):
        return HealthResult(True, f'{readiness.detail}; status_deep_ok={trim(deep_out)}', readiness.readiness_note)
    if deep_rc != 0:
        details.append(f'status_deep_rc={deep_rc}')
    if deep_out:
        details.append(trim(deep_out))
    return HealthResult(False, '; '.join(details) or 'gateway_health_probe_failed')


def fail(
    summary: str,
    *,
    result: str = 'unhealthy_after_recovery',
    next_step: str = 'inspect /tmp/openclaw/openclaw-<date>.log and ~/.openclaw/logs/gateway*.log; escalate upstream if recurring',
) -> int:
    # With --receipt-dir, the existing cron supervisor retains/redacts stderr
    # privately and forwards only the natural stdout message to the operator.
    print(
        json.dumps({'result': result, 'detail': summary, 'next': next_step}, sort_keys=True),
        file=sys.stderr,
    )
    if result == 'runtime_prereq_missing':
        message = 'The health check could not find the OpenClaw command.'
    elif result == 'restart_contract_unavailable':
        message = 'The gateway stopped responding and the restart request could not be confirmed.'
    else:
        message = 'The gateway failed its health check and recovery could not be confirmed.'
    print(scheduled_report('Gateway', message, status=ATTENTION))
    return 1


def main() -> int:
    openclaw_bin = resolve_openclaw_bin()
    if not openclaw_bin:
        return fail(
            'configured OpenClaw executable is unavailable',
            result='runtime_prereq_missing',
            next_step=('restore configured CLI ' + str(OPERATOR.require_path('paths.openclaw_cli')) + ' before retrying'),
        )

    precheck = probe_health(openclaw_bin)
    if precheck.healthy:
        print(scheduled_report('Gateway', precheck.readiness_note or 'The gateway is responding normally.',
                               status=ATTENTION if precheck.readiness_note else 'OK'))
        return 0

    try:
        restart_rc, restart_out, restart_request = request_safe_restart(openclaw_bin)
    except Exception as exc:
        return fail(
            f'safe restart request failed: {type(exc).__name__}: {exc}',
            result='restart_contract_unavailable',
            next_step='inspect the upstream gateway restart-handoff path; do not retry the restart blindly',
        )
    postcheck = HealthResult(False, 'safe restart request was not accepted')
    target_pid = restart_request['targetPid']
    if restart_request['requestAccepted'] is True and isinstance(target_pid, int):
        postcheck = observe_replacement(
            openclaw_bin,
            previous_pid=target_pid,
        )
    if restart_rc == 0 and restart_request['requestAccepted'] is True and postcheck.healthy:
        message = 'The gateway is responding again after a restart.'
        print(scheduled_report('Gateway', ' '.join(filter(None, (message, postcheck.readiness_note))),
                               status=ATTENTION if postcheck.readiness_note else RECOVERED))
        return 0

    return fail(
        '; '.join(
            filter(
                None,
                [
                    f'postcheck={postcheck.detail}',
                    f'precheck={precheck.detail}',
                    f'restart_rc={restart_rc}' if restart_rc != 0 else '',
                    'restart_request_accepted={}'.format(
                        str(restart_request['requestAccepted']).lower()
                    ),
                    f"restart_request_status={restart_request['requestStatus']}",
                    f"restart_target_pid={restart_request['targetPid']}",
                    trim(restart_out),
                ],
            )
        )
    )


if __name__ == '__main__':
    raise SystemExit(main())
