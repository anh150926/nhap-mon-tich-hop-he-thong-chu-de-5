"""Read-only structure/syntax check; does not start services or verify business behavior."""
import ast
import json
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    manifest = json.loads((root / 'docs/PROJECT_STRUCTURE.json').read_text(encoding='utf-8-sig'))
    errors = []
    counts = {'files': 0, 'python': 0, 'json': 0}
    for item in manifest['files']:
        target = (root / item['path']).resolve()
        if not target.is_relative_to(root) or not target.is_file():
            errors.append('Missing/invalid path: ' + item['path'])
            continue
        counts['files'] += 1
        try:
            if target.suffix == '.py':
                ast.parse(target.read_text(encoding='utf-8-sig'), filename=item['path'])
                counts['python'] += 1
            elif target.suffix == '.json':
                json.loads(target.read_text(encoding='utf-8-sig'))
                counts['json'] += 1
        except (SyntaxError, ValueError) as exc:
            errors.append(item['path'] + ': ' + str(exc))
    if errors:
        raise SystemExit('\n'.join(errors))
    print(json.dumps(counts))
    print('Structure/syntax only; backend behavior and test evidence are not verified.')


if __name__ == '__main__':
    main()
