const validatorDeclaration = /(?:^|\/)src\/plugins\/computer-use-validators\.generated\.d\.ts$/;

// The static validator generator emits standalone functions with one unknown argument.
// Skip comments and quoted text so an example declaration cannot create a type edge.
const predicateOrLiteral = /\/\*[\s\S]*?\*\/|\/\/[^\r\n]*|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`|(\bexport\s+function\s+validate\w+\(\s*value:\s*unknown,?\s*\):\s*value\s+is\s+)import\((["'])\.\/computer-use-schemas\.js\2\)\.([A-Za-z_$][\w$]*)(?=;)/g;

/** Expose the generated type predicates to Knip 6.40's named-import analysis. */
export function compileValidatorDeclaration(source, filePath) {
  if (!validatorDeclaration.test(filePath.replaceAll("\\", "/"))) return source;

  const types = new Set();
  const projected = source.replace(predicateOrLiteral, (text, signature, _quote, name) => {
    if (!signature) return text;
    types.add(name);
    return signature + name;
  });
  if (types.size === 0) return source;
  const newline = source.includes("\r\n") ? "\r\n" : "\n";
  return `import type { ${[...types].join(", ")} } from "./computer-use-schemas.js";${newline}${projected}`;
}
