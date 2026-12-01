"""Exercise the stock TalkBack service only in this disposable Android job."""
import json
import pathlib
import re
import subprocess
import time
import xml.etree.ElementTree as ET

A = pathlib.Path("evidence")
PKG = "com.google.android.marvin.talkback"
SERVICE = PKG + "/.TalkBackService"
SOURCE = json.loads((A / "result.json").read_text())
R = {"status": "BLOCKED", "targetSHA": SOURCE["targetSHA"],
     "version": (A / "talkback-package.txt").read_text().split("versionName=")[-1].strip(),
     "displaySpeechOutput": False, "captured": [], "humanAudioListening": "UNVERIFIED"}


def adb(*args, timeout=20):
    return subprocess.run(["adb", *args], check=True, capture_output=True, timeout=timeout).stdout


def shell(*args):
    return adb("shell", *args).decode(errors="replace")


def screenshot(name):
    png = adb("exec-out", "screencap", "-p")
    if png.startswith(b"\x89PNG\r\n\x1a\n"):
        (A / (name + ".png")).write_bytes(png)


def xml(name):
    shell("uiautomator", "dump", "/sdcard/pr51-talkback.xml")
    raw = adb("exec-out", "cat", "/sdcard/pr51-talkback.xml")
    (A / (name + ".xml")).write_bytes(raw)
    return ET.fromstring(raw)


def bounds(s):
    return [int(x) for x in re.findall(r"\d+", s)]


def tap(n):
    x0, y0, x1, y1 = bounds(n.get("bounds"))
    shell("input", "tap", str((x0+x1)//2), str((y0+y1)//2))


def find_label(name, labels, scrolls=4):
    for j in range(scrolls + 1):
        tree = xml(f"{name}-{j}")
        for n in tree.iter("node"):
            if n.get("package") == PKG and (n.get("text") in labels or n.get("content-desc") in labels):
                return n, tree
        if j != scrolls:
            shell("input", "swipe", "530", "1850", "530", "650", "380")
    raise RuntimeError(f"TalkBack UI item unavailable: {labels}")


def enclosing_switch(tree, node):
    parents = {c:p for p in tree.iter() for c in p}
    while node in parents:
        node = parents[node]
        for child in node.iter("node"):
            if child.get("checkable") == "true" and child.get("checked") in {"true","false"}:
                return child
    raise RuntimeError("display speech toggle state not observable")


def verify_emulator():
    if shell("getprop", "ro.kernel.qemu").strip() != "1":
        raise RuntimeError("refusing to change accessibility on a non-emulator device")
    if not SOURCE.get("talkBackPackagePresent"):
        raise RuntimeError("no stock TalkBack package")
    if "android.permission.BIND_ACCESSIBILITY_SERVICE" not in (A / "talkback-package.txt").read_text():
        raise RuntimeError("TalkBack service metadata missing")


try:
    verify_emulator()
    settings = shell("am", "start", "-W", "-n", PKG + "/com.android.talkback.TalkBackPreferencesActivity")
    (A / "tb-settings-start.txt").write_text(settings)
    if "Error" in settings:
        raise RuntimeError("TalkBack settings could not be opened")
    advanced, _ = find_label("tb-advanced", {"Advanced settings", "Advanced"})
    tap(advanced)
    developer, _ = find_label("tb-developer", {"Developer settings", "Developer options"})
    tap(developer)
    speech_labels = {"Display speech output", "Show speech output"}
    speech, tree = find_label("tb-speech-setting", speech_labels)
    if enclosing_switch(tree, speech).get("checked") != "true":
        tap(speech)
        speech, tree = find_label("tb-speech-enabled", speech_labels, 0)
    if enclosing_switch(tree, speech).get("checked") != "true":
        raise RuntimeError("TalkBack Display speech output did not enable")
    R["displaySpeechOutput"] = True
    shell("input", "keyevent", "KEYCODE_HOME")
    shell("settings", "put", "secure", "enabled_accessibility_services", SERVICE)
    shell("settings", "put", "secure", "accessibility_enabled", "1")
    for _ in range(9):
        time.sleep(1)
        services = shell("dumpsys", "accessibility")
        (A / "tb-service.txt").write_text(services)
        if any("Bound" in line and PKG in line for line in services.splitlines()):
            break
    actual = shell("settings", "get", "secure", "enabled_accessibility_services")
    if SERVICE not in actual:
        raise RuntimeError("TalkBack service not enabled")
    R["configuredService"] = SERVICE
    screenshot("tb-service-enabled")
    shell("am", "start", "-W", "-a", "android.intent.action.VIEW",
          "-d", "exp://127.0.0.1:8081", "-p", "host.exp.exponent")
    time.sleep(3)
    screenshot("tb-before-exploration")
    # A horizontal one-finger TalkBack swipe moves to the next accessibility
    # target. Explore from the initial heading through the four tab controls.
    for index in range(14):
        shell("input", "touchscreen", "swipe", "330", "1010", "760", "1010", "180")
        screenshot(f"tb-swipe-{index:02d}-a")
        time.sleep(0.30)
        screenshot(f"tb-swipe-{index:02d}-b")
        time.sleep(0.50)
    # Independently check touch exploration just inside each tab's hit box.
    tabs = SOURCE["visualStates"][-1]["tabs"]
    for index, tab in enumerate(tabs):
        x0, y0, x1, y1 = bounds(tab["bounds"])
        x, y = (x0 + x1)//2, (y0 + y1)//2
        shell("input", "touchscreen", "swipe", str(x-14), str(y), str(x+14), str(y), "340")
        screenshot(f"tb-touch-{index}-a")
        time.sleep(0.25)
        screenshot(f"tb-touch-{index}-b")
        R["captured"].append(tab["tab"])
    R["status"] = "CAPTURED_REVIEW_OVERLAY_REQUIRED"
except Exception as exc:
    R["reason"] = str(exc)
    try:
        screenshot("tb-blocked")
    except Exception:
        pass
finally:
    (A / "talkback-result.json").write_text(json.dumps(R, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(R, ensure_ascii=False))
