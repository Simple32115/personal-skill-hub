#!/usr/bin/env python3
"""
Render a Vue 3 + Vite scaffold for a brand-new project.
"""

from __future__ import annotations

import argparse
import json
import shutil
import textwrap
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Render a Vue 3 + Vite project scaffold."
    )
    parser.add_argument("--output-dir", required=True, help="Parent output directory")
    parser.add_argument("--project-name", required=True, help="Project directory name")
    parser.add_argument(
        "--package-manager",
        choices=["npm", "pnpm", "yarn", "bun"],
        default="npm",
        help="Package manager used in the printed next steps",
    )
    parser.add_argument(
        "--typescript",
        action="store_true",
        help="Generate TypeScript files and config",
    )
    parser.add_argument(
        "--with-router",
        action="store_true",
        help="Generate Vue Router baseline",
    )
    parser.add_argument(
        "--with-pinia",
        action="store_true",
        help="Generate Pinia baseline",
    )
    parser.add_argument(
        "--with-element-plus",
        action="store_true",
        help="Generate Element Plus baseline",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite the target project directory if it already exists",
    )
    return parser.parse_args()


def kebab_case(value: str) -> str:
    return (
        value.strip()
        .replace("_", "-")
        .replace(" ", "-")
        .replace("/", "-")
        .replace("\\", "-")
    )


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(content).lstrip("\n"), encoding="utf-8")


def package_json(args: argparse.Namespace) -> str:
    dependencies = {
        "vue": "latest",
    }
    dev_dependencies = {
        "@vitejs/plugin-vue": "latest",
        "vite": "latest",
    }

    scripts = {
        "dev": "vite",
        "build": "vite build",
        "preview": "vite preview",
    }

    if args.typescript:
        dev_dependencies["typescript"] = "latest"
        dev_dependencies["vue-tsc"] = "latest"
        scripts["build"] = "vue-tsc --noEmit && vite build"
        scripts["type-check"] = "vue-tsc --noEmit"

    if args.with_router:
        dependencies["vue-router"] = "latest"

    if args.with_pinia:
        dependencies["pinia"] = "latest"

    if args.with_element_plus:
        dependencies["element-plus"] = "latest"

    pkg = {
        "name": kebab_case(args.project_name),
        "private": True,
        "version": "0.0.0",
        "type": "module",
        "scripts": scripts,
        "dependencies": dependencies,
        "devDependencies": dev_dependencies,
    }
    return json.dumps(pkg, indent=2, ensure_ascii=False) + "\n"


def vite_config(args: argparse.Namespace) -> str:
    return textwrap.dedent(
        f"""
        import {{ defineConfig }} from 'vite'
        import vue from '@vitejs/plugin-vue'
        import {{ fileURLToPath, URL }} from 'node:url'

        export default defineConfig({{
          plugins: [vue()],
          resolve: {{
            alias: {{
              '@': fileURLToPath(new URL('./src', import.meta.url)),
            }},
          }},
        }})
        """
    ).strip() + "\n"


def tsconfig_json() -> str:
    config = {
        "compilerOptions": {
            "target": "ES2020",
            "useDefineForClassFields": True,
            "module": "ESNext",
            "moduleResolution": "Node",
            "strict": True,
            "jsx": "preserve",
            "sourceMap": True,
            "resolveJsonModule": True,
            "isolatedModules": True,
            "esModuleInterop": True,
            "lib": ["ES2020", "DOM", "DOM.Iterable"],
            "types": ["vite/client"],
            "baseUrl": ".",
            "paths": {
                "@/*": ["src/*"],
            },
        },
        "include": ["src/**/*.ts", "src/**/*.vue", "env.d.ts"],
    }
    return json.dumps(config, indent=2, ensure_ascii=False) + "\n"


def jsconfig_json() -> str:
    config = {
        "compilerOptions": {
            "baseUrl": ".",
            "paths": {
                "@/*": ["src/*"],
            },
        },
        "exclude": ["node_modules", "dist"],
    }
    return json.dumps(config, indent=2, ensure_ascii=False) + "\n"


def main_entry(args: argparse.Namespace) -> str:
    extension = "ts" if args.typescript else "js"
    lines = [
        "import { createApp } from 'vue'",
        "import App from './App.vue'",
        "import './style.css'",
    ]

    if args.with_router:
        lines.append(f"import router from './router/index.{extension}'")
    if args.with_pinia:
        lines.append("import { createPinia } from 'pinia'")
    if args.with_element_plus:
        lines.append("import ElementPlus from 'element-plus'")
        lines.append("import 'element-plus/dist/index.css'")

    lines.append("")
    lines.append("const app = createApp(App)")

    if args.with_router:
        lines.append("app.use(router)")
    if args.with_pinia:
        lines.append("app.use(createPinia())")
    if args.with_element_plus:
        lines.append("app.use(ElementPlus)")

    lines.append("app.mount('#app')")
    return "\n".join(lines) + "\n"


def app_vue(args: argparse.Namespace) -> str:
    if args.with_router:
        script_tag = (
            '<script setup lang="ts">\nconst title = \'Project scaffold is ready\'\n</script>'
            if args.typescript
            else "<script setup>\nconst title = 'Project scaffold is ready'\n</script>"
        )
        return textwrap.dedent(
            f"""
            <template>
              <div class="app-shell">
                <header class="app-header">
                  <div>
                    <p class="eyebrow">Vue 3 + Vite</p>
                    <h1>{{{{ title }}}}</h1>
                  </div>
                  <nav class="app-nav">
                    <RouterLink to="/">Home</RouterLink>
                    <RouterLink to="/about">About</RouterLink>
                  </nav>
                </header>
                <main class="app-main">
                  <RouterView />
                </main>
              </div>
            </template>

            {script_tag}
            """
        ).strip() + "\n"

    if args.typescript and args.with_pinia:
        script_block = """
        <script setup lang="ts">
        import { storeToRefs } from 'pinia'
        import { useCounterStore } from './stores/counter'

        const counterStore = useCounterStore()
        const { count, doubleCount } = storeToRefs(counterStore)
        </script>
        """
    elif args.with_pinia:
        script_block = """
        <script setup>
        import { storeToRefs } from 'pinia'
        import { useCounterStore } from './stores/counter'

        const counterStore = useCounterStore()
        const { count, doubleCount } = storeToRefs(counterStore)
        </script>
        """
    elif args.typescript:
        script_block = """
        <script setup lang="ts">
        const title = 'Project scaffold is ready'
        </script>
        """
    else:
        script_block = """
        <script setup>
        const title = 'Project scaffold is ready'
        </script>
        """

    if args.with_pinia:
        content_block = """
        <section class="hero-card">
          <p class="eyebrow">Vue 3 + Vite</p>
          <h1>Project scaffold is ready</h1>
          <p class="description">
            This project was created from the local Vue scaffold script.
          </p>
          <div class="counter-row">
            <span>Count: {{ count }}</span>
            <span>Double: {{ doubleCount }}</span>
            <button class="primary-button" @click="counterStore.increment()">
              Increment
            </button>
          </div>
        </section>
        """
    else:
        content_block = """
        <section class="hero-card">
          <p class="eyebrow">Vue 3 + Vite</p>
          <h1>{{ title }}</h1>
          <p class="description">
            Start from here and extend the project with routes, stores, APIs, and business modules.
          </p>
        </section>
        """

    return (
        textwrap.dedent(
            f"""
            <template>
              <main class="standalone-page">
            {textwrap.indent(textwrap.dedent(content_block).strip(), '    ')}
              </main>
            </template>

            {textwrap.dedent(script_block).strip()}
            """
        ).strip()
        + "\n"
    )


def router_index(args: argparse.Namespace) -> str:
    return textwrap.dedent(
        f"""
        import {{ createRouter, createWebHistory }} from 'vue-router'
        import HomeView from '@/views/HomeView.vue'
        import AboutView from '@/views/AboutView.vue'

        const router = createRouter({{
          history: createWebHistory(),
          routes: [
            {{
              path: '/',
              name: 'home',
              component: HomeView,
            }},
            {{
              path: '/about',
              name: 'about',
              component: AboutView,
            }},
          ],
        }})

        export default router
        """
    ).strip() + "\n"


def home_view(args: argparse.Namespace) -> str:
    if args.typescript and args.with_pinia:
        script_block = """
        <script setup lang="ts">
        import { storeToRefs } from 'pinia'
        import { useCounterStore } from '@/stores/counter'

        const counterStore = useCounterStore()
        const { count, doubleCount } = storeToRefs(counterStore)
        </script>
        """
        store_block = """
        <div class="counter-row">
          <span>Count: {{ count }}</span>
          <span>Double: {{ doubleCount }}</span>
          <button class="primary-button" @click="counterStore.increment()">
            Increment
          </button>
        </div>
        """
    elif args.with_pinia:
        script_block = """
        <script setup>
        import { storeToRefs } from 'pinia'
        import { useCounterStore } from '@/stores/counter'

        const counterStore = useCounterStore()
        const { count, doubleCount } = storeToRefs(counterStore)
        </script>
        """
        store_block = """
        <div class="counter-row">
          <span>Count: {{ count }}</span>
          <span>Double: {{ doubleCount }}</span>
          <button class="primary-button" @click="counterStore.increment()">
            Increment
          </button>
        </div>
        """
    elif args.typescript:
        script_block = """
        <script setup lang="ts">
        const features = ['Vue 3', 'Vite', 'Alias @ -> src']
        </script>
        """
        store_block = """
        <ul class="feature-list">
          <li v-for="feature in features" :key="feature">{{ feature }}</li>
        </ul>
        """
    else:
        script_block = """
        <script setup>
        const features = ['Vue 3', 'Vite', 'Alias @ -> src']
        </script>
        """
        store_block = """
        <ul class="feature-list">
          <li v-for="feature in features" :key="feature">{{ feature }}</li>
        </ul>
        """

    ui_block = ""
    if args.with_element_plus:
        ui_block = """
        <el-alert
          title="Element Plus is enabled"
          type="success"
          :closable="false"
          show-icon
        />
        """

    return (
        textwrap.dedent(
            f"""
            <template>
              <section class="hero-card">
                <p class="eyebrow">Home</p>
                <h2>Vue starter page</h2>
                <p class="description">
                  Replace this page with your first business module or layout shell.
                </p>
            {textwrap.indent(textwrap.dedent(ui_block).strip(), '    ') if ui_block else ''}
            {textwrap.indent(textwrap.dedent(store_block).strip(), '    ')}
              </section>
            </template>

            {textwrap.dedent(script_block).strip()}
            """
        ).replace("\n\n\n", "\n\n").strip()
        + "\n"
    )


def about_view(args: argparse.Namespace) -> str:
    return textwrap.dedent(
        f"""
        <template>
          <section class="hero-card">
            <p class="eyebrow">About</p>
            <h2>Scaffold decisions</h2>
            <ul class="feature-list">
              <li>Language: {"TypeScript" if args.typescript else "JavaScript"}</li>
              <li>Router: {"enabled" if args.with_router else "disabled"}</li>
              <li>Pinia: {"enabled" if args.with_pinia else "disabled"}</li>
              <li>Element Plus: {"enabled" if args.with_element_plus else "disabled"}</li>
            </ul>
          </section>
        </template>
        """
    ).strip() + "\n"


def counter_store(args: argparse.Namespace) -> str:
    if args.typescript:
        return textwrap.dedent(
            """
            import { defineStore } from 'pinia'

            interface CounterState {
              count: number
            }

            export const useCounterStore = defineStore('counter', {
              state: (): CounterState => ({
                count: 0,
              }),
              getters: {
                doubleCount: (state) => state.count * 2,
              },
              actions: {
                increment() {
                  this.count += 1
                },
              },
            })
            """
        ).strip() + "\n"

    return textwrap.dedent(
        """
        import { defineStore } from 'pinia'

        export const useCounterStore = defineStore('counter', {
          state: () => ({
            count: 0,
          }),
          getters: {
            doubleCount: (state) => state.count * 2,
          },
          actions: {
            increment() {
              this.count += 1
            },
          },
        })
        """
    ).strip() + "\n"


def style_css() -> str:
    return textwrap.dedent(
        """
        :root {
          font-family: "Segoe UI", "PingFang SC", sans-serif;
          line-height: 1.5;
          font-weight: 400;
          color: #1f2937;
          background:
            radial-gradient(circle at top left, rgba(14, 165, 233, 0.16), transparent 28%),
            linear-gradient(180deg, #f8fbff 0%, #eef5ff 100%);
          font-synthesis: none;
          text-rendering: optimizeLegibility;
          -webkit-font-smoothing: antialiased;
          -moz-osx-font-smoothing: grayscale;
        }

        * {
          box-sizing: border-box;
        }

        body {
          margin: 0;
          min-width: 320px;
          min-height: 100vh;
        }

        a {
          color: inherit;
          text-decoration: none;
        }

        button {
          font: inherit;
        }

        #app {
          min-height: 100vh;
        }

        .app-shell,
        .standalone-page {
          min-height: 100vh;
          padding: 32px 20px;
        }

        .app-shell {
          max-width: 1080px;
          margin: 0 auto;
        }

        .standalone-page {
          display: grid;
          place-items: center;
        }

        .app-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          gap: 16px;
          margin-bottom: 24px;
          padding: 24px;
          border-radius: 24px;
          background: rgba(255, 255, 255, 0.82);
          box-shadow: 0 24px 60px rgba(15, 23, 42, 0.08);
          backdrop-filter: blur(14px);
        }

        .app-main {
          display: grid;
          gap: 20px;
        }

        .app-nav {
          display: flex;
          gap: 12px;
          flex-wrap: wrap;
        }

        .app-nav a {
          padding: 10px 14px;
          border-radius: 999px;
          background: rgba(14, 165, 233, 0.08);
          color: #0369a1;
          font-weight: 600;
        }

        .router-link-active {
          background: #0369a1;
          color: #ffffff;
        }

        .hero-card {
          width: min(100%, 760px);
          margin: 0 auto;
          padding: 32px;
          border-radius: 28px;
          background: rgba(255, 255, 255, 0.9);
          box-shadow: 0 28px 70px rgba(15, 23, 42, 0.1);
        }

        .eyebrow {
          margin: 0 0 12px;
          font-size: 12px;
          font-weight: 700;
          letter-spacing: 0.18em;
          text-transform: uppercase;
          color: #0369a1;
        }

        h1,
        h2 {
          margin: 0 0 16px;
          color: #0f172a;
        }

        .description {
          margin: 0 0 20px;
          color: #475569;
        }

        .counter-row {
          display: flex;
          flex-wrap: wrap;
          gap: 12px;
          align-items: center;
        }

        .feature-list {
          margin: 0;
          padding-left: 18px;
          color: #334155;
        }

        .primary-button {
          border: 0;
          border-radius: 999px;
          padding: 10px 16px;
          background: #0f172a;
          color: #ffffff;
          cursor: pointer;
        }

        .primary-button:hover {
          background: #1e293b;
        }

        @media (max-width: 720px) {
          .app-header {
            flex-direction: column;
            align-items: flex-start;
          }

          .hero-card {
            padding: 24px;
            border-radius: 22px;
          }
        }
        """
    ).strip() + "\n"


def gitignore() -> str:
    return textwrap.dedent(
        """
        node_modules/
        dist/
        .idea/
        .vscode/
        *.local
        """
    ).strip() + "\n"


def render_index_html(args: argparse.Namespace) -> str:
    extension = "ts" if args.typescript else "js"
    return textwrap.dedent(
        f"""
        <!doctype html>
        <html lang="en">
          <head>
            <meta charset="UTF-8" />
            <meta name="viewport" content="width=device-width, initial-scale=1.0" />
            <title>{args.project_name}</title>
          </head>
          <body>
            <div id="app"></div>
            <script type="module" src="/src/main.{extension}"></script>
          </body>
        </html>
        """
    ).strip() + "\n"


def install_command(package_manager: str) -> str:
    if package_manager == "npm":
        return "npm install"
    if package_manager == "pnpm":
        return "pnpm install"
    if package_manager == "yarn":
        return "yarn install"
    return "bun install"


def dev_command(package_manager: str) -> str:
    if package_manager == "npm":
        return "npm run dev"
    if package_manager == "pnpm":
        return "pnpm dev"
    if package_manager == "yarn":
        return "yarn dev"
    return "bun run dev"


def main() -> None:
    args = parse_args()
    project_root = Path(args.output_dir).expanduser().resolve() / args.project_name

    if project_root.exists():
        if not args.force:
            raise SystemExit(
                f"Target directory already exists: {project_root}. Use --force to overwrite."
            )
        shutil.rmtree(project_root)

    project_root.mkdir(parents=True, exist_ok=True)

    extension = "ts" if args.typescript else "js"

    write_file(project_root / ".gitignore", gitignore())
    write_file(project_root / "index.html", render_index_html(args))
    write_file(project_root / "package.json", package_json(args))
    write_file(project_root / f"vite.config.{extension}", vite_config(args))
    write_file(project_root / "src" / f"main.{extension}", main_entry(args))
    write_file(project_root / "src" / "App.vue", app_vue(args))
    write_file(project_root / "src" / "style.css", style_css())

    if args.typescript:
        write_file(project_root / "tsconfig.json", tsconfig_json())
        write_file(
            project_root / "env.d.ts",
            "/// <reference types=\"vite/client\" />\n",
        )
    else:
        write_file(project_root / "jsconfig.json", jsconfig_json())

    if args.with_router:
        write_file(project_root / "src" / "views" / "HomeView.vue", home_view(args))
        write_file(project_root / "src" / "views" / "AboutView.vue", about_view(args))
        write_file(
            project_root / "src" / "router" / f"index.{extension}",
            router_index(args),
        )

    if args.with_pinia:
        write_file(
            project_root / "src" / "stores" / f"counter.{extension}",
            counter_store(args),
        )

    print(f"[OK] Vue scaffold created at: {project_root}")
    print("")
    print("Next steps:")
    print(f'1. cd "{project_root}"')
    print(f"2. {install_command(args.package_manager)}")
    print(f"3. {dev_command(args.package_manager)}")


if __name__ == "__main__":
    main()
