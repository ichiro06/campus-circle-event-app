import XCTest
import XCUIAutomation

@MainActor final class PR51VoiceOverTests: XCTestCase {
    enum Stop: Error { case blocked(String), failed(String) }
    let titles = ["ホーム", "検索", "お気に入り", "マイページ"]
    let app = XCUIApplication(bundleIdentifier: "host.exp.Exponent")
    var observations: [[String: Any]] = []
    var speechTrace: [[String: Any]] = []
    var roleObserved = true
    var selectedSpeechObserved = true

    func check(_ condition: Bool, _ message: String) throws {
        if !condition { throw Stop.failed(message) }
    }
    func tab(_ title: String) -> XCUIElement {
        app.buttons.matching(NSPredicate(format: "label BEGINSWITH %@", title)).firstMatch
    }
    func attach(_ name: String, _ text: String) {
        let a = XCTAttachment(string: text); a.name = name; a.lifetime = .keepAlways; add(a)
    }
    func normalized(_ s: String) -> String { s.replacingOccurrences(of: "\\s+", with: " ", options: .regularExpression).lowercased() }
    func selected(_ s: String) -> Bool {
        let n = normalized(s)
        if ["未選択", "not selected", "unselected"].contains(where: n.contains) { return false }
        return ["選択中", "選択済", "選択され", "selected"].contains(where: n.contains)
    }
    func role(_ s: String) -> Bool {
        let n = normalized(s)
        return ["タブ", "ボタン", "tab", "button"].contains(where: n.contains)
    }
    func nameCount(_ title: String, _ text: String) -> Int {
        text.components(separatedBy: title).count - 1
    }
    func checkDecoration(_ text: String) throws {
        let n = normalized(text)
        let words = ["house", "magnifying", "heart", "person", "虫眼鏡", "拡大鏡", "人物", "ハウス", "ハート", "四角", "□"]
        try check(!words.contains(where: n.contains), "decorative symbol name in VoiceOver output")
        let pua = text.unicodeScalars.contains { (0xE000...0xF8FF).contains($0.value) || (0xF0000...0xFFFFD).contains($0.value) || (0x100000...0x10FFFD).contains($0.value) }
        try check(!pua, "private-use glyph in VoiceOver output")
    }
    func understoodSpeech(_ text: String, title: String) -> Bool {
        var remainder = normalized(text.replacingOccurrences(of: title, with: ""))
        // Unknown extra words BLOCK the result instead of silently passing an icon name.
        let metadata = ["選択されています", "ダブルタップして選択します", "ダブルタップして有効にします", "ダブルタップして開きます", "double-tap to activate", "double tap to activate", "選択されている", "選択済み", "選択中", "未選択", "tab bar", "tab", "button", "selected", "unselected", "out of", "of", "タブバー", "タブ", "ボタン", "項目"]
        for token in metadata.sorted(by: { $0.count > $1.count }) { remainder = remainder.replacingOccurrences(of: token, with: "") }
        remainder = remainder.replacingOccurrences(of: "[0-9０-９\\s,，、。.:：/／()（）「」個中分の番目]+", with: "", options: .regularExpression)
        return remainder.isEmpty
    }
    func openExpoLinkIfPrompted() {
        // Disposable CI simulator, after opening only the known loopback URL.
        // Accept precisely the Expo Go link confirmation; never dismiss an
        // unrelated alert or alter permissions.
        let springboard = XCUIApplication(bundleIdentifier: "com.apple.springboard")
        let hosts = [springboard, app]
        let deadline = Date().addingTimeInterval(10)
        while Date() < deadline {
            for host in hosts {
                let linkTitle = NSPredicate(format: "label CONTAINS %@ AND (label BEGINSWITH %@ OR label CONTAINS %@)", "Expo Go", "Open in", "開きますか")
                for dialog in host.alerts.allElementsBoundByIndex {
                    guard dialog.staticTexts.matching(linkTitle).firstMatch.exists else { continue }
                    for action in ["Open", "開く"] where dialog.buttons[action].exists {
                        dialog.buttons[action].tap()
                        return
                    }
                }
            }
            if tab(titles[0]).exists { return }
            Thread.sleep(forTimeInterval: 0.5)
        }
    }

    func testHomeSpeech() throws { try verifyTabSpeech(selectedTitle: "ホーム") }
    func testSearchSpeech() throws { try verifyTabSpeech(selectedTitle: "検索") }
    func testFavoritesSpeech() throws { try verifyTabSpeech(selectedTitle: "お気に入り") }
    func testProfileSpeech() throws { try verifyTabSpeech(selectedTitle: "マイページ") }

    private func verifyTabSpeech(selectedTitle: String) throws {
        continueAfterFailure = false
        var status = "BLOCKED"
        var reason = "service or app not ready"
        do {
            guard #available(iOS 27.0, *) else { throw Stop.blocked("iOS 27 required") }
            executionTimeAllowance = 360
            app.activate()
            openExpoLinkIfPrompted()
            // Both Expo Go overlays can arrive late after a cold Metro bundle.
            let tabDeadline = Date().addingTimeInterval(180)
            var onboardingDismissed = false
            var toolsDismissed = false
            var tabsReady = false
            while Date() < tabDeadline {
                let all = app.descendants(matching: .any)
                let tour = all.matching(NSPredicate(format: "label BEGINSWITH[c] %@", "This is the developer menu.")).firstMatch
                if !onboardingDismissed && tour.exists {
                    let next = app.buttons["Continue"]
                    if next.exists && next.isHittable {
                        print("VOQA_STAGE=dismiss Expo Go developer menu onboarding")
                        next.tap()
                        onboardingDismissed = true
                        continue
                    }
                }
                let source = all.matching(NSPredicate(format: "label == %@", "Source code explorer")).firstMatch
                let info = all.matching(NSPredicate(format: "label == %@", "Copy system info")).firstMatch
                if !toolsDismissed && source.exists && info.exists {
                    print("VOQA_STAGE=dismiss Expo Go tools panel")
                    let close = app.buttons.matching(NSPredicate(format: "label IN %@", ["Close", "Dismiss", "閉じる", "xmark"])).firstMatch
                    if close.exists && close.isHittable {
                        close.tap()
                    } else {
                        // Known iPhone 17 portrait screenshot: the close control is
                        // at (0.915, 0.111). Only act with both verified panel markers.
                        app.coordinate(withNormalizedOffset: CGVector(dx: 0.915, dy: 0.111)).tap()
                    }
                    toolsDismissed = true
                }
                if titles.allSatisfy({ tab($0).exists && tab($0).isHittable }) {
                    tabsReady = true
                    break
                }
                Thread.sleep(forTimeInterval: 0.5)
            }
            guard tabsReady else {
                throw Stop.blocked("actual Expo Go did not expose four hittable product tabs")
            }
            print("VOQA_STAGE=four product tabs hittable")
            let vo = XCUIDevice.shared.voiceOverService
            defer { try? vo.disable() }
            do {
                if vo.isEnabled { try vo.disable() }
                tab(selectedTitle).tap()
                let selectedReady = NSPredicate(format: "selected == true")
                let selection = XCTNSPredicateExpectation(predicate: selectedReady, object: tab(selectedTitle))
                guard XCTWaiter.wait(for: [selection], timeout: 5) == .completed else {
                    throw Stop.failed("tab selected trait did not change")
                }
                for t in titles { try check(tab(t).isSelected == (t == selectedTitle), "selected traits disagree") }
                print("VOQA_STAGE=enable VoiceOver for " + selectedTitle)
                try vo.enable()
                print("VOQA_STAGE=VoiceOver enabled for " + selectedTitle)
                // Re-enabling may report enabled before the next navigation
                // command is accepted. Retry only initialization, never an
                // in-tab sweep where a retry could skip an extra focus stop.
                Thread.sleep(forTimeInterval: 1.5)
                var initial: XCUIVoiceOverService.Output?
                var initialError: Error?
                for attempt in 0..<3 {
                    do {
                        print("VOQA_STAGE=establish VoiceOver focus attempt " + String(attempt + 1))
                        initial = try (attempt == 1 ? vo.moveBackward() : vo.moveForward())
                        break
                    } catch {
                        let ns = error as NSError
                        let recoverable = ns.code == 3 && (ns.domain == "com.apple.xctest.voiceoverservice" || ns.domain == "AXVoiceOverAutomationErrorDomain")
                        guard recoverable else { throw error }
                        initialError = error
                        speechTrace.append(["selectedTab": selectedTitle, "phase": "initialize", "attempt": attempt + 1, "error": ns.localizedDescription])
                        Thread.sleep(forTimeInterval: 1.5)
                    }
                }
                guard var output = initial else {
                    throw Stop.blocked("failed to establish spoken focus after three attempts for " + selectedTitle + ": " + String(describing: initialError))
                }
                var found = false
                // Find the first TAB, avoiding identically named page headings.
                for step in 0..<60 {
                    speechTrace.append(["selectedTab": selectedTitle, "phase": "seek", "step": step, "speech": output.utterance])
                    if nameCount(titles[0], output.utterance) == 1 && role(output.utterance) { found = true; break }
                    output = try vo.moveForward()
                }
                guard found else { throw Stop.blocked("could not identify tab focus in bounded VoiceOver traversal") }
                for index in 0..<titles.count {
                    if index > 0 { output = try vo.moveForward() }
                    let spoken = output.utterance
                    let current = try vo.currentSpeech().utterance
                    try check(!spoken.isEmpty && !current.isEmpty, "empty VoiceOver output")
                    speechTrace.append(["selectedTab": selectedTitle, "expectedTab": titles[index], "phase": "tab", "speech": spoken, "currentSpeech": current])
                    if normalized(spoken) != normalized(current) && nameCount(titles[index], current) != 1 {
                        throw Stop.blocked("currentSpeech did not identify the same focus as navigation; inspect both utterances")
                    }
                    try checkDecoration(spoken)
                    for title in titles {
                        try check(nameCount(title, spoken) == (title == titles[index] ? 1 : 0), "tab name absent, duplicated, or extra focus between tabs")
                    }
                    let hasRole = role(spoken)
                    roleObserved = roleObserved && hasRole
                    let saysSelected = selected(spoken)
                    if titles[index] == selectedTitle && !saysSelected { selectedSpeechObserved = false }
                    try check(!saysSelected || titles[index] == selectedTitle, "VoiceOver announced an unselected tab as selected")
                    observations.append(["selectedTab": selectedTitle, "focusedTab": titles[index], "speech": spoken, "currentSpeech": current, "roleObserved": hasRole, "elementType": String(describing: tab(titles[index]).elementType), "isSelected": tab(titles[index]).isSelected])
                    guard understoodSpeech(spoken, title: titles[index]) else { throw Stop.blocked("unrecognized extra speech vocabulary; inspect transcript") }
                }
            }
            guard selectedSpeechObserved else { throw Stop.blocked("selected trait passed but spoken selection vocabulary unverified; inspect transcript") }
            status = "PASS"; reason = "four real VoiceOver observations for selected state: " + selectedTitle
        } catch Stop.failed(let detail) { status = "FAIL"; reason = detail
        } catch Stop.blocked(let detail) { status = "BLOCKED"; reason = detail
        } catch { status = "BLOCKED"; reason = "VoiceOver service/setup threw: \(error)" }
        let report: [String: Any] = ["status": status, "reason": reason, "targetSHA": "e92915fdc090dd088977b1962edd340d118af18c", "testedBundleId": "host.exp.Exponent", "selectedScenario": selectedTitle, "observations": observations, "speechTrace": speechTrace, "roleObserved": roleObserved, "humanAudioListening": "UNVERIFIED"]
        let data = try JSONSerialization.data(withJSONObject: report, options: [.sortedKeys])
        let text = String(decoding: data, as: UTF8.self)
        attach("voiceover-report.json", text)
        attach("expo-accessibility-tree.txt", app.debugDescription)
        let image = XCTAttachment(screenshot: app.screenshot()); image.name = "real-expo-go"; image.lifetime = .keepAlways; add(image)
        print("VOQA_REPORT_JSON=" + text)
        if status != "PASS" { XCTFail(status + ": " + reason) }
    }
}
