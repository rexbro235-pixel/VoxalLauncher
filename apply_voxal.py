#!/usr/bin/env python3
"""Turns a fresh ZalithLauncher2 fork into Voxal Launcher. Run from the repo root."""
from pathlib import Path

APP = Path("ZalithLauncher")
JAVA = APP / "src/main/java/com/movtery/zalithlauncher"

def edit(path, old, new):
    text = path.read_text(encoding="utf-8")
    if new in text:
        return print("already done:", path)
    if text.count(old) != 1:
        raise SystemExit(f"FAILED: {path}: expected one match for {old!r}. Upstream code changed.")
    path.write_text(text.replace(old, new), encoding="utf-8")
    print("patched:", path)

# 1. Name (license: a modified version must use a different name)
props = APP / "gradle.properties"
edit(props, "launcher_name=ZalithLauncher", "launcher_name=VoxalLauncher")
edit(props, "launcher_app_name=Zalith Launcher", "launcher_app_name=Voxal Launcher")
edit(props, "launcher_short_name=ZL2", "launcher_short_name=Voxal")

# 2. Own package ID, so it installs beside the original
edit(APP / "build.gradle.kts",
     'applicationId = zalithPackageName\n        applicationIdSuffix = ".v2"',
     'applicationId = "com.voxal.launcher"')

# 3. Smaller, faster release build, signed with the public test key
edit(APP / "build.gradle.kts",
     'isShrinkResources = true\n            signingConfig = signingConfigs.getByName("releaseBuild")',
     'isShrinkResources = true\n            signingConfig = signingConfigs.getByName("debugBuild")')

# 4. Required "unofficial modified version" notice
edit(JAVA / "ui/screens/splash/WelcomeScreen.kt",
     "text = BuildKeys.LAUNCHER_NAME,\n            style = if (compact)",
     'text = BuildKeys.LAUNCHER_NAME + " (Unofficial mod)",\n            style = if (compact)')
edit(JAVA / "ui/screens/main/MainScreen.kt",
     "text = BuildKeys.LAUNCHER_IDENTIFIER,",
     'text = BuildKeys.LAUNCHER_IDENTIFIER + " (Unofficial)",')

# 5. Low-end preset: first launch only, so user changes are never overwritten
edit(JAVA / "setting/SettingsInitializer.kt",
     "        GameSettings.ramAllocation.save(ram)\n",
     """        GameSettings.ramAllocation.save(ram)
        // Voxal low-end preset: phones with less than 4 GB RAM
        if (getTotalMemory(context).bytesToMB() < 4096) {
            RendererSettings.resolutionRatio.save(70)
        }
""")
print("Voxal patch applied.")
