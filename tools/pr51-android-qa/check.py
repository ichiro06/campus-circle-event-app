import json
import os
import pathlib
import re
import subprocess
import time
import urllib.request
import xml.etree.ElementTree as ET

ART = pathlib.Path("evidence")
TABS = ("ホーム", "検索", "お気に入り", "マイページ")
NAMES = ("home", "search", "favorites", "profile")
EXPONENT = "host.exp.exponent"
result = {"status": "BLOCKED", "targetSHA": os.environ["TARGET_SHA"], "visualStates": [],
          "talkBackSpeech": "UNVERIFIED", "humanAudioListening": "UNVERIFIED"}


def adb(*args, timeout=20):
    return subprocess.run(
        ["adb", *args], check=True, capture_output=True, timeout=timeout,
    ).stdout


def inspect():
    adb("shell", "uiautomator", "dump", "/sdcard/pr51-window.xml")
    raw = adb("exec-out", "cat", "/sdcard/pr51-window.xml")
    (ART / "last-window.xml").write_bytes(raw)
    return ET.fromstring(raw), raw


def center(n):
    x0, y0, x1, y1 = (int(x) for x in re.findall(r"\d+", n.get("bounds", "")))
    return (x0+x1)//2, (y0+y1)//2


def tap(n):
    x, y = center(n)
    adb("shell", "input", "tap", str(x), str(y))


def find_tabs(tree):
    candidates = {}
    for n in tree.iter("node"):
        if n.get("package") != EXPONENT or n.get("clickable") != "true":
            continue
        label = n.get("content-desc", "")
        title = next((t for t in TABS if label == t or label.startswith(t + ",")), None)
        if title is None:
            texts = [c.get("text") for c in n.iter("node")]
            matches = [t for t in TABS if t in texts]
            if len(matches) == 1:
                title = matches[0]
        if title is not None:
            candidates[title] = n
    return candidates


def known_expo_overlay(tree):
    texts = {n.get("text", "") for n in tree.iter("node")}
    if {"Campus Circle", "Go home", "Toggle performance monitor"}.issubset(texts):
        for n in tree.iter("node"):
            if n.get("package") == EXPONENT and n.get("content-desc") == "Close":
                tap(n)
                return
    known = {"Continue", "Continue to app", "Got it"}
    for n in tree.iter("node"):
        if n.get("package") == EXPONENT and n.get("text") in known:
            tap(n)
            return
    texts = [n.get("text", "") for n in tree.iter("node")]
    if any("Source code explorer" in t or "Copy system info" in t or "Developer menu" in t for t in texts):
        adb("shell", "input", "keyevent", "4")


def await_tabs(timeout=250, expected_selection=None):
    deadline = time.monotonic() + timeout
    error = "no app tabs found"
    while time.monotonic() < deadline:
        try:
            tree, raw = inspect()
            tabs = find_tabs(tree)
            if set(tabs) == set(TABS):
                selected = [t for t in TABS if tabs[t].get("selected") == "true"]
                if expected_selection is None or selected == [expected_selection]:
                    return tabs, raw, selected
                error = f"expected {expected_selection} selected, saw {selected}"
            else:
                known_expo_overlay(tree)
        except (subprocess.SubprocessError, ET.ParseError) as exc:
            error = str(exc)
        time.sleep(1)
    raise RuntimeError(error)


def screenshot(name):
    data = adb("exec-out", "screencap", "-p")
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise RuntimeError("ADB did not return a screenshot")
    (ART / (name + ".png")).write_bytes(data)


try:
    result["sdk"] = adb("shell", "getprop", "ro.build.version.sdk").decode().strip()
    package = adb("shell", "pm", "list", "packages", "com.google.android.marvin.talkback").decode()
    result["talkBackPackagePresent"] = "com.google.android.marvin.talkback" in package
    (ART / "accessibility-service-before.txt").write_bytes(adb("shell", "dumpsys", "accessibility"))
    if result["talkBackPackagePresent"]:
        info = adb("shell", "dumpsys", "package", "com.google.android.marvin.talkback").decode()
        (ART / "talkback-package.txt").write_text("\n".join(line for line in info.splitlines()
            if any(token in line for token in ("versionName=", "versionCode=", "TalkBackService", "BIND_ACCESSIBILITY_SERVICE"))))
    await_tabs()
    for name, title in zip(NAMES, TABS):
        tabs, _, _ = await_tabs(timeout=25)
        tap(tabs[title])
        tabs, raw, selected = await_tabs(timeout=30, expected_selection=title)
        time.sleep(0.7)
        screenshot(name)
        (ART / (name + ".xml")).write_bytes(raw)
        states = []
        for t in TABS:
            n = tabs[t]
            label = n.get("content-desc", "")
            if label and label.count(t) != 1:
                raise RuntimeError(f"incorrect or duplicate Android accessibility name {label!r}")
            states.append({"tab": t, "label": label, "roleClass": n.get("class"),
                           "selected": t in selected, "bounds": n.get("bounds")})
        result["visualStates"].append({"active": title, "tabs": states})
    with urllib.request.urlopen("http://127.0.0.1:8799/__qa/status", timeout=5) as stream:
        receipt = stream.read()
    (ART / "mock-status.json").write_bytes(receipt)
    if not any(x["method"] == "GET" and x["path"] == "/api/v1/circles"
               for x in json.loads(receipt)["requests"]):
        raise RuntimeError("real app mock receipt missing")
    result["status"] = "SCREENSHOTS_AND_UI_STATE_PASS"
except Exception as exc:
    result["reason"] = str(exc)
    try:
        screenshot("blocked")
    except Exception:
        pass
    raise
finally:
    (ART / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    try:
        (ART / "logcat.txt").write_bytes(adb("logcat", "-d", "-t", "1200"))
    except Exception:
        pass
    print(json.dumps(result, ensure_ascii=False))
