# PayMesh frontend learning checkpoint

The current routes are `/` and `/merchants` for numbered merchant pagination,
and `/payments/new` for a typed Material UI payment form. The form checks required
fields, UUID format, reference length and positive whole-number minor units.
Its Check inputs button performs local validation only; submission and a payment
list are the next exercises. A previously written POST helper is included but
is not connected to the rebuilt form.

This is practice code with unfinished exercises. See
[`../CHECKPOINT.md`](../CHECKPOINT.md) for the focused checks that pass,
the existing project-wide type errors, and limitations in earlier exercises.

## Original React + TypeScript + Vite setup notes

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Oxc](https://oxc.rs)
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/)

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Expanding the ESLint configuration

If you are developing a production application, we recommend updating the configuration to enable type-aware lint rules:

```js
export default defineConfig([
  globalIgnores(['dist']),
  {
    files: ['**/*.{ts,tsx}'],
    extends: [
      // Other configs...

      // Remove tseslint.configs.recommended and replace with this
      tseslint.configs.recommendedTypeChecked,
      // Alternatively, use this for stricter rules
      tseslint.configs.strictTypeChecked,
      // Optionally, add this for stylistic rules
      tseslint.configs.stylisticTypeChecked,

      // Other configs...
    ],
    languageOptions: {
      parserOptions: {
        project: ['./tsconfig.node.json', './tsconfig.app.json'],
        tsconfigRootDir: import.meta.dirname,
      },
      // other options...
    },
  },
])

```

You can also install [eslint-plugin-react-x](https://npmx.dev/package/eslint-plugin-react-x) and [eslint-plugin-react-dom](https://npmx.dev/package/eslint-plugin-react-dom) for React-specific lint rules:

```js
// eslint.config.js
import reactX from 'eslint-plugin-react-x'
import reactDom from 'eslint-plugin-react-dom'

export default defineConfig([
  globalIgnores(['dist']),
  {
    files: ['**/*.{ts,tsx}'],
    extends: [
      // Other configs...
      // Enable lint rules for React
      reactX.configs['recommended-typescript'],
      // Enable lint rules for React DOM
      reactDom.configs.recommended,
    ],
    languageOptions: {
      parserOptions: {
        project: ['./tsconfig.node.json', './tsconfig.app.json'],
        tsconfigRootDir: import.meta.dirname,
      },
      // other options...
    },
  },
])

```

## PayMesh quality practice

See `tests/README.md` for the unit/component/end-to-end boundaries and commands.
Run `npm run check` for types, app lint, tests and production build; run
`npm run test:coverage` for `coverage/index.html`. The broader `npm run lint`
includes the scratch learning file and currently reports its unused variables.

Use Chrome Network to inspect the actual URL, status and body. Use Chrome
Performance for main-thread/browser timing and React DevTools Profiler for React
rendering when that extension is available. These tools answer different
questions from coverage. No new browser extension or frontend OpenTelemetry
instrumentation has been installed by this setup.
