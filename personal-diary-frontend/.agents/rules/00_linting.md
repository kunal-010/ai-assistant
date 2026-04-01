# Linting and Formatting Standards

This project uses [Biome](https://biomejs.dev/) for linting and formatting, and TypeScript for type checking.

## Core Rules

1.  **Toolchain**:
    *   **Biome** is the single source of truth for formatting and linting.
    *   **TypeScript** (`tsc`) is used for type checking.
    *   Do **NOT** use ESLint or Prettier.

2.  **Formatting**:
    *   **Indentation**: Use **Tabs**.
    *   **Line Width**: 100 characters.
    *   **Quotes**: Double quotes (`"`) for both JS and JSX.
    *   **Semicolons**: Always use semicolons.

3.  **Linting**:
    *   Follow the `recommended` Biome ruleset.
    *   **Fixing Issues**: Use `npm run lint:fix` to automatically apply safe fixes.
    *   **Type Checking**: Ensure `npm run check` passes (it runs `tsc` and `biome check`).

4.  **Commands**:
    *   `npm run lint`: Check for linting errors (includes type check).
    *   `npm run lint:fix`: Fix linting errors automatically.
    *   `npm run format`: Format code.
    *   `npm run check`: Run full verification (types + lint + format).

## Agent Workflow

When modifying code:
1.  Make your changes.
2.  Run `npm run lint:fix` to format and fix safe lint errors.
3.  Run `npm run check` to verify types and remaining lint rules.
4.  If `npm run check` fails, fix the errors manually.
