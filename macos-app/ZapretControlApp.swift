import AppKit
import Foundation
import Darwin
import Dispatch

enum P {
    static let bg = NSColor(srgbRed: 0.043137, green: 0.050980, blue: 0.078431, alpha: 1)
    static let card = NSColor(srgbRed: 0.066667, green: 0.078431, blue: 0.109804, alpha: 1)
    static let input = NSColor(srgbRed: 0.054902, green: 0.066667, blue: 0.094118, alpha: 1)
    static let hover = NSColor(srgbRed: 0.129412, green: 0.152941, blue: 0.211765, alpha: 1)
    static let border = NSColor(srgbRed: 0.137255, green: 0.156863, blue: 0.211765, alpha: 1)
    static let borderSoft = NSColor(srgbRed: 0.105882, green: 0.121569, blue: 0.164706, alpha: 1)
    static let borderFocus = NSColor(srgbRed: 0.227451, green: 0.258824, blue: 0.329412, alpha: 1)
    static let text = NSColor(srgbRed: 0.933333, green: 0.941176, blue: 0.960784, alpha: 1)
    static let dim = NSColor(srgbRed: 0.639216, green: 0.662745, blue: 0.721569, alpha: 1)
    static let muted = NSColor(srgbRed: 0.478431, green: 0.509804, blue: 0.588235, alpha: 1)
    static let green = NSColor(srgbRed: 0.298039, green: 0.764706, blue: 0.541176, alpha: 1)
    static let red = NSColor(srgbRed: 0.898039, green: 0.282353, blue: 0.301961, alpha: 1)
    static let redSoft = NSColor(srgbRed: 0.898039, green: 0.549020, blue: 0.564706, alpha: 1)
    static let yellow = NSColor(srgbRed: 0.850980, green: 0.643137, blue: 0.254902, alpha: 1)
    static let primary = NSColor(srgbRed: 0.933333, green: 0.941176, blue: 0.960784, alpha: 1)
    static let primaryHover = NSColor(srgbRed: 0.968627, green: 0.972549, blue: 0.980392, alpha: 1)
    static let button = NSColor(srgbRed: 0.101961, green: 0.117647, blue: 0.156863, alpha: 1)
    static let knob = NSColor(srgbRed: 0.149020, green: 0.172549, blue: 0.219608, alpha: 1)
    static let knobBorder = NSColor(srgbRed: 0.192157, green: 0.219608, blue: 0.286275, alpha: 1)
    static let ledRing = NSColor(srgbRed: 0.027451, green: 0.035294, blue: 0.054902, alpha: 1)
    static let pillOn = NSColor(srgbRed: 0.070588, green: 0.101961, blue: 0.086275, alpha: 1)
    static let pillOnBorder = NSColor(srgbRed: 0.141176, green: 0.250980, blue: 0.184314, alpha: 1)
    static let onBorder = NSColor(srgbRed: 0.180392, green: 0.419608, blue: 0.305882, alpha: 1)
    static func ui(_ size: CGFloat, _ weight: NSFont.Weight = .regular) -> NSFont { NSFont.systemFont(ofSize: size, weight: weight) }
    static func mono(_ size: CGFloat) -> NSFont { NSFont.monospacedSystemFont(ofSize: size, weight: .regular) }
}

final class CardView: NSView {
    override init(frame frameRect: NSRect) {
        super.init(frame: frameRect)
        wantsLayer = true
        layer?.backgroundColor = P.card.cgColor
        layer?.cornerRadius = 12
        layer?.borderWidth = 1
        layer?.borderColor = P.border.cgColor
    }
    required init?(coder: NSCoder) { fatalError("init(coder:) is not supported") }
}

final class LedDot: NSView {
    private let core = CALayer()
    override init(frame frameRect: NSRect) {
        super.init(frame: frameRect)
        wantsLayer = true
        layer?.backgroundColor = P.ledRing.cgColor
        layer?.cornerRadius = frameRect.width / 2
        core.frame = CGRect(x: 2, y: 2, width: 6, height: 6)
        core.cornerRadius = 3
        core.backgroundColor = P.muted.cgColor
        layer?.addSublayer(core)
    }
    required init?(coder: NSCoder) { fatalError("init(coder:) is not supported") }
    func set(_ color: NSColor) { core.backgroundColor = color.cgColor }
}

final class StatusPillView: NSView {
    var active = false { didSet { needsDisplay = true } }
    var title = "" { didSet { needsDisplay = true } }
    override init(frame frameRect: NSRect) { super.init(frame: frameRect); wantsLayer = true }
    required init?(coder: NSCoder) { fatalError("init(coder:) is not supported") }
    override func draw(_ dirtyRect: NSRect) {
        let b = bounds.insetBy(dx: 0.5, dy: 0.5)
        let path = NSBezierPath(roundedRect: b, xRadius: 8, yRadius: 8)
        (active ? P.pillOn : P.card).setFill(); path.fill()
        (active ? P.pillOnBorder : P.border).setStroke(); path.lineWidth = 1; path.stroke()
        P.ledRing.setFill(); NSBezierPath(ovalIn: NSRect(x: 13, y: 11, width: 8, height: 8)).fill()
        (active ? P.green : P.muted).setFill(); NSBezierPath(ovalIn: NSRect(x: 14, y: 12, width: 6, height: 6)).fill()
        let attrs: [NSAttributedString.Key: Any] = [.font: P.ui(9, .semibold), .foregroundColor: active ? P.text : P.muted]
        let size = (title as NSString).size(withAttributes: attrs)
        (title as NSString).draw(at: NSPoint(x: 28, y: (bounds.height - size.height) / 2), withAttributes: attrs)
    }
}

final class LangSwitch: NSView {
    var en = false { didSet { needsDisplay = true } }
    var onToggle: (() -> Void)?
    override init(frame frameRect: NSRect) { super.init(frame: frameRect); wantsLayer = true }
    required init?(coder: NSCoder) { fatalError("init(coder:) is not supported") }
    override func mouseDown(with event: NSEvent) { onToggle?() }
    override func draw(_ dirtyRect: NSRect) {
        let b = bounds.insetBy(dx: 0.5, dy: 0.5)
        let track = NSBezierPath(roundedRect: b, xRadius: 8, yRadius: 8)
        P.input.setFill(); track.fill()
        P.border.setStroke(); track.lineWidth = 1; track.stroke()
        let knobRect = NSRect(x: en ? bounds.width - 46 : 2, y: 2, width: 44, height: bounds.height - 4)
        let knob = NSBezierPath(roundedRect: knobRect, xRadius: 6, yRadius: 6)
        P.knob.setFill(); knob.fill()
        P.knobBorder.setStroke(); knob.lineWidth = 1; knob.stroke()
        for (i, txt) in ["RU", "EN"].enumerated() {
            let on = (i == 1) == en
            let attrs: [NSAttributedString.Key: Any] = [.font: P.ui(8, .bold), .foregroundColor: on ? P.text : P.muted]
            let size = (txt as NSString).size(withAttributes: attrs)
            let cx = bounds.width * (i == 0 ? 0.26 : 0.74)
            (txt as NSString).draw(at: NSPoint(x: cx - size.width / 2, y: (bounds.height - size.height) / 2), withAttributes: attrs)
        }
    }
}

final class FlatButton: NSButton {
    private let primary: Bool
    private var hover = false
    private var tracking: NSTrackingArea?
    init(_ title: String, primary: Bool) {
        self.primary = primary
        super.init(frame: .zero)
        self.title = title
        isBordered = false
        bezelStyle = .regularSquare
        setButtonType(.momentaryChange)
        focusRingType = .none
    }
    required init?(coder: NSCoder) { fatalError("init(coder:) is not supported") }
    func updateTitle(_ t: String) { title = t; needsDisplay = true }
    override func updateTrackingAreas() {
        super.updateTrackingAreas()
        if let t = tracking { removeTrackingArea(t) }
        let t = NSTrackingArea(rect: bounds, options: [.mouseEnteredAndExited, .activeInKeyWindow, .inVisibleRect], owner: self, userInfo: nil)
        addTrackingArea(t); tracking = t
    }
    override func mouseEntered(with event: NSEvent) { hover = true; needsDisplay = true }
    override func mouseExited(with event: NSEvent) { hover = false; needsDisplay = true }
    override func draw(_ dirtyRect: NSRect) {
        let b = bounds.insetBy(dx: 0.5, dy: 0.5)
        let path = NSBezierPath(roundedRect: b, xRadius: 8, yRadius: 8)
        let fill = primary ? (hover ? P.primaryHover : P.primary) : (hover ? P.hover : P.button)
        let border = primary ? fill : (hover ? P.borderFocus : P.border)
        let fg = primary ? P.bg : P.text
        fill.setFill(); path.fill()
        border.setStroke(); path.lineWidth = 1; path.stroke()
        let style = NSMutableParagraphStyle(); style.alignment = .center
        let attrs: [NSAttributedString.Key: Any] = [.font: P.ui(9, .semibold), .foregroundColor: fg, .paragraphStyle: style]
        let h = (title as NSString).size(withAttributes: attrs).height
        (title as NSString).draw(in: NSRect(x: 0, y: (bounds.height - h) / 2, width: bounds.width, height: h), withAttributes: attrs)
    }
}

final class FlatCheck: NSView {
    var isOn = false { didSet { needsDisplay = true } }
    var onChange: ((Bool) -> Void)?
    private var hover = false
    private var tracking: NSTrackingArea?
    override init(frame frameRect: NSRect) { super.init(frame: frameRect); wantsLayer = true }
    required init?(coder: NSCoder) { fatalError("init(coder:) is not supported") }
    func set(_ v: Bool) { if isOn != v { isOn = v } }
    override func updateTrackingAreas() {
        super.updateTrackingAreas()
        if let t = tracking { removeTrackingArea(t) }
        let t = NSTrackingArea(rect: bounds, options: [.mouseEnteredAndExited, .activeInKeyWindow, .inVisibleRect], owner: self, userInfo: nil)
        addTrackingArea(t); tracking = t
    }
    override func mouseEntered(with event: NSEvent) { hover = true; needsDisplay = true }
    override func mouseExited(with event: NSEvent) { hover = false; needsDisplay = true }
    override func mouseDown(with event: NSEvent) { isOn.toggle(); onChange?(isOn) }
    override func draw(_ dirtyRect: NSRect) {
        let b = bounds.insetBy(dx: 0.5, dy: 0.5)
        let path = NSBezierPath(roundedRect: b, xRadius: 4, yRadius: 4)
        P.input.setFill(); path.fill()
        (isOn ? P.onBorder : (hover ? P.borderFocus : P.border)).setStroke(); path.lineWidth = 1; path.stroke()
        if isOn {
            let mark = NSBezierPath()
            mark.move(to: NSPoint(x: 4.5, y: 9.5))
            mark.line(to: NSPoint(x: 7.5, y: 6.5))
            mark.line(to: NSPoint(x: 13, y: 12))
            mark.lineWidth = 1.8
            mark.lineCapStyle = .round
            mark.lineJoinStyle = .round
            P.green.setStroke(); mark.stroke()
        }
    }
}

final class PowerRing: NSView {
    var active = false { didSet { needsDisplay = true } }
    override init(frame frameRect: NSRect) { super.init(frame: frameRect); wantsLayer = true }
    required init?(coder: NSCoder) { fatalError("init(coder:) is not supported") }
    override func draw(_ dirtyRect: NSRect) {
        let ring = NSBezierPath(ovalIn: NSRect(x: 1, y: 1, width: bounds.width - 2, height: bounds.height - 2))
        (active ? P.green : P.border).setStroke(); ring.lineWidth = 2; ring.stroke()
        let inner = NSBezierPath(ovalIn: NSRect(x: 6, y: 6, width: bounds.width - 12, height: bounds.height - 12))
        P.borderSoft.setStroke(); inner.lineWidth = 1; inner.stroke()
        let glyph = active ? P.green : P.muted
        let arc = NSBezierPath()
        arc.appendArc(withCenter: NSPoint(x: bounds.midX, y: bounds.midY), radius: 13, startAngle: 115, endAngle: 425, clockwise: false)
        arc.lineWidth = 2.6; arc.lineCapStyle = .round
        glyph.setStroke(); arc.stroke()
        let line = NSBezierPath()
        line.move(to: NSPoint(x: bounds.midX, y: bounds.midY + 13))
        line.line(to: NSPoint(x: bounds.midX, y: bounds.midY + 1))
        line.lineWidth = 2.6; line.lineCapStyle = .round
        glyph.setStroke(); line.stroke()
    }
}

final class SelectField: NSControl {
    var items: [String] = [] { didSet { needsDisplay = true } }
    var index = 0 { didSet { needsDisplay = true } }
    var placeholder = "" { didSet { needsDisplay = true } }
    private var hover = false
    private var tracking: NSTrackingArea?
    override init(frame frameRect: NSRect) { super.init(frame: frameRect); wantsLayer = true }
    required init?(coder: NSCoder) { fatalError("init(coder:) is not supported") }
    override func updateTrackingAreas() {
        super.updateTrackingAreas()
        if let t = tracking { removeTrackingArea(t) }
        let t = NSTrackingArea(rect: bounds, options: [.mouseEnteredAndExited, .activeInKeyWindow, .inVisibleRect], owner: self, userInfo: nil)
        addTrackingArea(t); tracking = t
    }
    override func mouseEntered(with event: NSEvent) { hover = true; needsDisplay = true }
    override func mouseExited(with event: NSEvent) { hover = false; needsDisplay = true }
    override func draw(_ dirtyRect: NSRect) {
        let b = bounds.insetBy(dx: 0.5, dy: 0.5)
        let path = NSBezierPath(roundedRect: b, xRadius: 8, yRadius: 8)
        P.input.setFill(); path.fill()
        (hover ? P.borderFocus : P.border).setStroke(); path.lineWidth = 1; path.stroke()
        let empty = items.isEmpty
        let text = empty ? placeholder : items[min(index, items.count - 1)]
        let attrs: [NSAttributedString.Key: Any] = [.font: P.ui(9), .foregroundColor: empty ? P.muted : P.text]
        let size = (text as NSString).size(withAttributes: attrs)
        (text as NSString).draw(at: NSPoint(x: 12, y: (bounds.height - size.height) / 2), withAttributes: attrs)
        let cx = bounds.width - 16
        let cy = bounds.height / 2 - 1
        let chevron = NSBezierPath()
        chevron.move(to: NSPoint(x: cx - 4, y: cy + 2))
        chevron.line(to: NSPoint(x: cx, y: cy - 2))
        chevron.line(to: NSPoint(x: cx + 4, y: cy + 2))
        chevron.lineWidth = 1.6
        chevron.lineCapStyle = .round
        chevron.lineJoinStyle = .round
        P.dim.setStroke(); chevron.stroke()
    }
    override func mouseDown(with event: NSEvent) {
        guard !items.isEmpty else { return }
        let menu = NSMenu()
        menu.autoenablesItems = false
        for (i, t) in items.enumerated() {
            let mi = NSMenuItem(title: t, action: #selector(choose(_:)), keyEquivalent: "")
            mi.target = self
            mi.tag = i
            menu.addItem(mi)
        }
        menu.popUp(positioning: nil, at: NSPoint(x: 0, y: 0), in: self)
    }
    @objc private func choose(_ sender: NSMenuItem) {
        index = sender.tag
        sendAction(action, to: target)
    }
}

final class FlatField: NSView {
    private let field = NSTextField()
    override init(frame frameRect: NSRect) {
        super.init(frame: frameRect)
        wantsLayer = true
        layer?.backgroundColor = P.input.cgColor
        layer?.cornerRadius = 8
        layer?.borderWidth = 1
        layer?.borderColor = P.border.cgColor
        field.isBordered = false
        field.drawsBackground = false
        field.textColor = P.text
        field.font = P.mono(10)
        field.focusRingType = .none
        field.frame = NSRect(x: 10, y: (frameRect.height - 18) / 2, width: frameRect.width - 20, height: 18)
        addSubview(field)
    }
    required init?(coder: NSCoder) { fatalError("init(coder:) is not supported") }
    var stringValue: String {
        get { field.stringValue }
        set { field.stringValue = newValue }
    }
}

@main
struct ZapretControlMain {
    static func main() {
        let app = NSApplication.shared
        let delegate = AppDelegate()
        app.delegate = delegate
        app.setActivationPolicy(.regular)
        app.run()
    }
}
final class AppDelegate: NSObject, NSApplicationDelegate {
    private var window: NSWindow!
    private var lang: String = "ru"
    private var statusPill: StatusPillView!
    private var langSwitch: LangSwitch!
    private var powerRing: PowerRing!
    private var stateLabel: NSTextField!
    private var subLabel: NSTextField!
    private var strategyPopup: SelectField!
    private var logView: NSTextView!
    private var tgDot: LedDot!
    private var tgStatusLabel: NSTextField!
    private var tgPortField: FlatField!
    private var checkLabels: [String: (LedDot, NSTextField)] = [:]
    private var appAutoBtn: FlatCheck!
    private var tgAutoBtn: FlatCheck!
    private var tgStartButton: FlatButton!
    private var timer: Timer?
    private let fm = FileManager.default
    private var lblStrategy: NSTextField!
    private var lblChecks: NSTextField!
    private var lblSettings: NSTextField!
    private var lblSettingsNote: NSTextField!
    private var lblLog: NSTextField!
    private var lblAppAuto: NSTextField!
    private var lblTgAuto: NSTextField!
    private var lblPort: NSTextField!
    private var btnRestart: FlatButton!
    private var btnFolder: FlatButton!
    private var btnApply: FlatButton!
    private var btnCheck: FlatButton!
    private var btnTgSettings: FlatButton!
    private var btnTgConnect: FlatButton!
    private var btnTgStop: FlatButton!
    private var btnOpenZapret: FlatButton!
    private var appSupport: URL { fm.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0].appendingPathComponent("ZapretControl", isDirectory: true) }
    private var stateURL: URL { appSupport.appendingPathComponent("state.json") }
    private var tgDir: URL { appSupport.appendingPathComponent("tgproxy", isDirectory: true) }
    private var tgApp: URL { tgDir.appendingPathComponent("TgWsProxy.app", isDirectory: true) }
    private var tgBin: URL {
        if let bundle = Bundle(url: tgApp), let executable = bundle.executableURL { return executable }
        return tgApp.appendingPathComponent("Contents/MacOS/TgWsProxy")
    }
    private var tgLog: URL { tgDir.appendingPathComponent("tg-ws-proxy.log") }
    private var tgVersionFile: URL { tgDir.appendingPathComponent("version") }
    private var tgCheckFile: URL { appSupport.appendingPathComponent("tgproxy.checked") }
    private var tgConf: URL { fm.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0].appendingPathComponent("TgWsProxy/config.json") }
    private var tgPlist: URL { fm.homeDirectoryForCurrentUser.appendingPathComponent("Library/LaunchAgents/com.flowseal.tg-ws-proxy.plist") }
    private var appPlist: URL { fm.homeDirectoryForCurrentUser.appendingPathComponent("Library/LaunchAgents/io.github.wnadiee.zapretcontrol.plist") }
    private let tgReleaseAPI = "https://api.github.com/repos/Flowseal/tg-ws-proxy/releases/latest"
    private let tgAssetName = "TgWsProxy_macos_universal.dmg"
    private let tgFallbackTag = "v1.12.0"
    private let tgFallbackURL = "https://github.com/Flowseal/tg-ws-proxy/releases/download/v1.12.0/TgWsProxy_macos_universal.dmg"
    private let tgFallbackSHA = "566c470e6eafef5c7d37dfb7d2829863c4e1666f00b888f248b619e793be334d"
    private var installingTg = false
    func applicationDidFinishLaunching(_ notification: Notification) {
        try? fm.createDirectory(at: appSupport, withIntermediateDirectories: true)
        try? fm.createDirectory(at: tgDir, withIntermediateDirectories: true)
        try? fm.createDirectory(at: tgConf.deletingLastPathComponent(), withIntermediateDirectories: true)
        ensureTgConfig()
        lang = loadState()["lang"] as? String ?? "ru"
        buildUI()
        applyLanguage()
        timer = Timer.scheduledTimer(withTimeInterval: 2.0, repeats: true) { [weak self] _ in self?.refresh() }
        refresh()
        runChecks()
        checkTgUpdate()
    }
    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }
    private func s(_ ru: String, _ en: String) -> String { lang == "en" ? en : ru }
    private func loadState() -> [String: Any] {
        guard let d = try? Data(contentsOf: stateURL), let o = try? JSONSerialization.jsonObject(with: d) as? [String: Any] else { return [:] }
        return o
    }
    private func saveState(_ st: [String: Any]) {
        var cur = loadState(); for (k,v) in st { cur[k]=v }
        if let d = try? JSONSerialization.data(withJSONObject: cur, options: [.prettyPrinted]) { try? d.write(to: stateURL, options: .atomic) }
    }
    private func buildUI() {
        let pageH: CGFloat = 958
        let rect = NSRect(x: 0, y: 0, width: 900, height: pageH)
        window = NSWindow(contentRect: rect, styleMask: [.titled, .closable, .miniaturizable], backing: .buffered, defer: false)
        window.title = "Zapret Control"
        window.center()
        window.appearance = NSAppearance(named: .darkAqua)
        window.backgroundColor = P.bg
        window.isMovableByWindowBackground = true
        NSApp.appearance = NSAppearance(named: .darkAqua)
        let cv = NSView(frame: rect)
        cv.wantsLayer = true
        cv.layer?.backgroundColor = P.bg.cgColor
        window.contentView = cv
        let title = label("ZAPRET", 23, .bold, P.text)
        place(title, cv, 24, 8, 240, 34)
        langSwitch = LangSwitch(frame: .zero)
        langSwitch.onToggle = { [weak self] in self?.toggleLanguage() }
        place(langSwitch, cv, 600, 18, 92, 30)
        statusPill = StatusPillView(frame: .zero)
        place(statusPill, cv, 704, 18, 172, 30)
        let rule = NSView(frame: .zero)
        rule.wantsLayer = true
        rule.layer?.backgroundColor = P.borderSoft.cgColor
        place(rule, cv, 24, 64, 852, 1)

        let svc = card(24, 76, 852, 132, in: cv)
        powerRing = PowerRing(frame: .zero)
        place(powerRing, svc, 24, 34, 64, 64)
        stateLabel = label(s("Активен","Active"), 17, .semibold, P.text)
        place(stateLabel, svc, 108, 30, 250, 24)
        subLabel = monoLabel("", 9, P.dim)
        place(subLabel, svc, 110, 62, 480, 18)
        btnOpenZapret = addBtn(svc, s("Открыть ZapretMac","Open ZapretMac"), 372, 26, 184, 32, #selector(openZapretMac), false)
        btnRestart = addBtn(svc, s("Перезапустить","Restart"), 568, 26, 130, 32, #selector(restartTg), false)
        btnFolder = addBtn(svc, s("Папка","Folder"), 710, 26, 118, 32, #selector(openLists), false)

        let strat = card(24, 220, 852, 92, in: cv)
        lblStrategy = label(s("Стратегия","Strategy"), 9, .semibold, P.muted)
        place(lblStrategy, strat, 24, 14, 300, 16)
        strategyPopup = SelectField(frame: .zero)
        strategyPopup.items = ["(ZapretMac)"]
        strategyPopup.placeholder = "(ZapretMac)"
        place(strategyPopup, strat, 24, 42, 642, 32)
        btnApply = addBtn(strat, s("Применить","Apply"), 678, 42, 150, 32, #selector(openZapretMac), true)

        let checks = card(24, 324, 852, 224, in: cv)
        lblChecks = label(s("Проверка доступа","Access check"), 9, .semibold, P.muted)
        place(lblChecks, checks, 24, 14, 300, 16)
        let names = ["YouTube","Discord","Roblox","SoundCloud","Telegram"]
        for (i, name) in names.enumerated() {
            let top = 46 + CGFloat(i) * 28
            let dot = LedDot(frame: NSRect(x: 0, y: 0, width: 10, height: 10))
            place(dot, checks, 26, top + 4, 10, 10)
            let nl = label(name, 10, .semibold, P.text)
            place(nl, checks, 42, top - 2, 220, 18)
            let sl = monoLabel(s("проверка...","checking..."), 9, P.dim)
            sl.alignment = .right
            place(sl, checks, 500, top - 2, 328, 18)
            if i < 4 {
                let line = NSView(frame: .zero)
                line.wantsLayer = true
                line.layer?.backgroundColor = P.borderSoft.cgColor
                place(line, checks, 24, top + 22, 804, 1)
            }
            checkLabels[name] = (dot, sl)
        }
        btnCheck = addBtn(checks, s("Проверить","Check"), 24, 182, 124, 32, #selector(runChecks), false)

        let settings = card(24, 560, 852, 128, in: cv)
        lblSettings = label(s("Настройки","Settings"), 9, .semibold, P.muted)
        place(lblSettings, settings, 24, 14, 300, 16)
        lblSettingsNote = label(s("Стратегия, Game Filter и IPSet настраиваются в ZapretMac", "Strategy, Game Filter and IPSet are configured in ZapretMac"), 9, .regular, P.dim)
        place(lblSettingsNote, settings, 24, 50, 620, 18)
        let openSettings = addBtn(settings, s("Открыть ZapretMac","Open ZapretMac"), 24, 82, 180, 32, #selector(openZapretMac), false)
        _ = openSettings
        lblAppAuto = label(s("Автозапуск приложения","App autostart"), 9, .regular, P.text)
        place(lblAppAuto, settings, 560, 90, 220, 16)
        appAutoBtn = FlatCheck(frame: .zero)
        appAutoBtn.onChange = { [weak self] _ in self?.toggleAppAutostart() }
        place(appAutoBtn, settings, 795, 88, 18, 18)

        let tg = card(24, 700, 852, 112, in: cv)
        let tgTitle = label("Telegram / TgProxy", 9, .semibold, P.muted)
        place(tgTitle, tg, 24, 14, 300, 16)
        tgDot = LedDot(frame: NSRect(x: 0, y: 0, width: 10, height: 10))
        place(tgDot, tg, 26, 44, 10, 10)
        tgStatusLabel = label("", 10, .semibold, P.dim)
        place(tgStatusLabel, tg, 42, 36, 420, 20)
        lblPort = label(s("Порт","Port"), 9, .regular, P.dim)
        place(lblPort, tg, 24, 84, 40, 18)
        tgPortField = FlatField(frame: NSRect(x: 0, y: 0, width: 84, height: 32))
        tgPortField.stringValue = "\(tgPort())"
        place(tgPortField, tg, 66, 76, 84, 32)
        addBtn(tg, "OK", 158, 76, 48, 32, #selector(saveTgPort), false)
        btnTgSettings = addBtn(tg, s("Настройки","Settings"), 214, 76, 110, 32, #selector(openTgSettings), false)
        tgStartButton = addBtn(tg, s("Запустить","Start"), 472, 30, 116, 32, #selector(startTg), false)
        btnTgConnect = addBtn(tg, s("Подключить Telegram","Connect Telegram"), 600, 30, 160, 32, #selector(connectTelegram), true)
        btnTgStop = addBtn(tg, s("Стоп","Stop"), 768, 30, 60, 32, #selector(stopTg), false)
        lblTgAuto = label(s("Автозапуск TgProxy","TgProxy autostart"), 9, .regular, P.dim)
        place(lblTgAuto, tg, 420, 84, 360, 16)
        tgAutoBtn = FlatCheck(frame: .zero)
        tgAutoBtn.onChange = { [weak self] _ in self?.toggleTgAutostart() }
        place(tgAutoBtn, tg, 795, 88, 18, 18)

        lblLog = label(s("Журнал","Log"), 9, .semibold, P.muted)
        place(lblLog, cv, 24, 832, 120, 16)
        let scroll = NSScrollView(frame: .zero)
        scroll.hasVerticalScroller = true
        scroll.autohidesScrollers = true
        scroll.scrollerStyle = .overlay
        scroll.drawsBackground = true
        scroll.backgroundColor = P.input
        scroll.wantsLayer = true
        scroll.layer?.cornerRadius = 8
        scroll.layer?.borderWidth = 1
        scroll.layer?.borderColor = P.borderSoft.cgColor
        scroll.layer?.masksToBounds = true
        place(scroll, cv, 24, 852, 852, 82)
        logView = NSTextView(frame: scroll.bounds)
        logView.isEditable = false
        logView.drawsBackground = true
        logView.backgroundColor = P.input
        logView.textColor = P.dim
        logView.font = P.mono(11)
        logView.textContainerInset = NSSize(width: 10, height: 8)
        scroll.documentView = logView
        window.makeKeyAndOrderFront(nil)
        NSApp.activate(ignoringOtherApps: true)
        log(s("Готово.", "Ready."))
    }
    private func place(_ v: NSView, _ p: NSView, _ x: CGFloat, _ top: CGFloat, _ w: CGFloat, _ h: CGFloat) {
        v.frame = NSRect(x: x, y: p.bounds.height - top - h, width: w, height: h)
        p.addSubview(v)
    }
    private func card(_ x: CGFloat, _ top: CGFloat, _ w: CGFloat, _ h: CGFloat, in parent: NSView) -> NSView {
        let v = CardView(frame: NSRect(x: 0, y: 0, width: w, height: h))
        place(v, parent, x, top, w, h)
        return v
    }
    private func label(_ text: String, _ size: CGFloat, _ weight: NSFont.Weight, _ color: NSColor) -> NSTextField {
        let l = NSTextField(labelWithString: text)
        l.font = P.ui(size, weight)
        l.textColor = color
        l.lineBreakMode = .byTruncatingTail
        return l
    }
    private func monoLabel(_ text: String, _ size: CGFloat, _ color: NSColor) -> NSTextField {
        let l = NSTextField(labelWithString: text)
        l.font = P.mono(size)
        l.textColor = color
        l.lineBreakMode = .byTruncatingTail
        return l
    }
    @discardableResult private func addBtn(_ p: NSView, _ t: String, _ x: CGFloat, _ top: CGFloat, _ w: CGFloat, _ h: CGFloat, _ sel: Selector, _ primary: Bool) -> FlatButton {
        let b = FlatButton(t, primary: primary)
        b.target = self
        b.action = sel
        place(b, p, x, top, w, h)
        return b
    }
    private func select(_ items: [String], _ placeholder: String) -> SelectField {
        let f = SelectField(frame: .zero)
        f.items = items
        f.placeholder = placeholder
        return f
    }
    private func tgConfig() -> [String: Any] {
        guard let data = try? Data(contentsOf: tgConf),
              let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any] else { return [:] }
        return obj
    }
    @discardableResult private func saveTgConfig(_ cfg: [String: Any]) -> Bool {
        guard let data = try? JSONSerialization.data(withJSONObject: cfg, options: [.prettyPrinted]) else { return false }
        return (try? data.write(to: tgConf, options: .atomic)) != nil
    }
    private func ensureTgConfig() {
        var cfg = tgConfig()
        let existed = fm.fileExists(atPath: tgConf.path)
        var changed = !existed
        let defaults: [String: Any] = [
            "port": 1443, "host": "127.0.0.1", "buf_kb": 256, "pool_size": 4, "log_max_mb": 5,
        ]
        for (key, value) in defaults where cfg[key] == nil {
            cfg[key] = value
            changed = true
        }
        if let oldPool = cfg["pool"] as? Int, cfg["pool_size"] == nil {
            cfg["pool_size"] = oldPool
            changed = true
        }
        if cfg["pool"] != nil {
            cfg.removeValue(forKey: "pool")
            changed = true
        }
        for key in ["port", "buf_kb", "pool_size", "log_max_mb"] {
            if let text = cfg[key] as? String, let value = Int(text) {
                cfg[key] = value
                changed = true
            }
        }
        if (cfg["secret"] as? String)?.isEmpty ?? true {
            let raw = UUID().uuidString.replacingOccurrences(of: "-", with: "").lowercased()
            let raw2 = UUID().uuidString.replacingOccurrences(of: "-", with: "").lowercased()
            cfg["secret"] = String((raw + raw2).prefix(32))
            changed = true
        }
        if changed { _ = saveTgConfig(cfg) }
    }
    private func tgPort() -> Int {
        if let p = tgConfig()["port"] as? Int { return p }
        if let s = tgConfig()["port"] as? String, let p = Int(s) { return p }
        return 1443
    }
    private func tgHost() -> String {
        let host = (tgConfig()["host"] as? String ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
        return host.isEmpty ? "127.0.0.1" : host
    }
    private func tgSecret() -> String? {
        guard let secret = tgConfig()["secret"] as? String, !secret.isEmpty else { return nil }
        return secret
    }
    private func linkHost() -> String {
        let host = tgHost()
        return (host == "0.0.0.0" || host == "::" || host == "*") ? "127.0.0.1" : host
    }
    private func portOpen(_ port: Int, host: String? = nil) -> Bool {
        guard port >= 1, port <= 65535 else { return false }
        var addr = sockaddr_in()
        addr.sin_len = UInt8(MemoryLayout<sockaddr_in>.size)
        addr.sin_family = sa_family_t(AF_INET)
        addr.sin_port = in_port_t(UInt16(port).bigEndian)
        let configured = host ?? tgHost()
        let target = configured == "0.0.0.0" ? "127.0.0.1" : configured
        if inet_pton(AF_INET, target, &addr.sin_addr) != 1 {
            inet_pton(AF_INET, "127.0.0.1", &addr.sin_addr)
        }
        let sfd = socket(AF_INET, SOCK_STREAM, 0)
        if sfd < 0 { return false }
        let flags = fcntl(sfd, F_GETFL, 0)
        _ = fcntl(sfd, F_SETFL, flags | O_NONBLOCK)
        let r = withUnsafePointer(to: &addr) {
            $0.withMemoryRebound(to: sockaddr.self, capacity: 1) {
                connect(sfd, $0, socklen_t(MemoryLayout<sockaddr_in>.size))
            }
        }
        var ok = r == 0
        if !ok && errno == EINPROGRESS {
            var pfd = pollfd(fd: sfd, events: Int16(POLLOUT), revents: 0)
            if poll(&pfd, 1, 300) > 0 {
                var err: Int32 = 0
                var len = socklen_t(MemoryLayout<Int32>.size)
                if getsockopt(sfd, SOL_SOCKET, SO_ERROR, &err, &len) == 0 && err == 0 { ok = true }
            }
        }
        close(sfd)
        return ok
    }
    @discardableResult private func run(_ path: String, _ args: [String]) -> Int32 {
        let p = Process(); p.executableURL = URL(fileURLWithPath: path); p.arguments = args
        p.standardOutput = FileHandle.nullDevice
        p.standardError = FileHandle.nullDevice
        do { try p.run() } catch { return -1 }
        p.waitUntilExit()
        return p.terminationStatus
    }
    private func runOutput(_ path: String, _ args: [String]) -> (Int32, String) {
        let p = Process(); p.executableURL = URL(fileURLWithPath: path); p.arguments = args
        let pipe = Pipe(); p.standardOutput = pipe; p.standardError = pipe
        do { try p.run() } catch { return (1, "") }
        let data = pipe.fileHandleForReading.readDataToEndOfFile()
        p.waitUntilExit()
        return (p.terminationStatus, String(data: data, encoding: .utf8) ?? "")
    }
    private func httpData(_ url: URL, timeout: TimeInterval = 20) -> Data? {
        var result: Data?
        let sem = DispatchSemaphore(value: 0)
        var request = URLRequest(url: url, timeoutInterval: timeout)
        request.setValue("ZapretControl/1.0", forHTTPHeaderField: "User-Agent")
        request.setValue("application/vnd.github+json", forHTTPHeaderField: "Accept")
        URLSession.shared.dataTask(with: request) { data, _, _ in
            result = data
            sem.signal()
        }.resume()
        _ = sem.wait(timeout: .now() + timeout + 5)
        return result
    }
    private func tgRelease(fallback: Bool) -> (tag: String, url: String, sha: String)? {
        if let api = URL(string: tgReleaseAPI), let data = httpData(api),
           let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
           let tag = obj["tag_name"] as? String,
           let assets = obj["assets"] as? [[String: Any]] {
            for asset in assets where (asset["name"] as? String) == tgAssetName {
                let digest = asset["digest"] as? String ?? ""
                var sha = digest.hasPrefix("sha256:") ? String(digest.dropFirst(7)) : ""
                if sha.isEmpty && tag == tgFallbackTag { sha = tgFallbackSHA }
                if !sha.isEmpty, let url = asset["browser_download_url"] as? String {
                    return (tag, url, sha)
                }
            }
        }
        if fallback { return (tgFallbackTag, tgFallbackURL, tgFallbackSHA) }
        return nil
    }
    private func sha256File(_ path: String) -> String? {
        let (code, out) = runOutput("/usr/bin/shasum", ["-a", "256", path])
        guard code == 0, let first = out.split(whereSeparator: { $0 == " " || $0 == "\t" }).first else { return nil }
        return String(first).lowercased()
    }
    private func tgInstalledVersion() -> String? {
        guard let value = try? String(contentsOf: tgVersionFile, encoding: .utf8) else { return nil }
        let trimmed = value.trimmingCharacters(in: .whitespacesAndNewlines)
        return trimmed.isEmpty ? nil : trimmed
    }
    private func tgCheckDue() -> Bool {
        guard let attrs = try? fm.attributesOfItem(atPath: tgCheckFile.path),
              let date = attrs[.modificationDate] as? Date else { return true }
        return Date().timeIntervalSince(date) >= 86400
    }
    private func markTgChecked() {
        let stamp = ISO8601DateFormatter().string(from: Date())
        try? stamp.write(to: tgCheckFile, atomically: true, encoding: .utf8)
    }
    private func downloadAndInstall(_ release: (tag: String, url: String, sha: String)) -> Bool {
        let tmp = tgDir.appendingPathComponent("tg.dmg")
        try? fm.removeItem(at: tmp)
        let code = run("/usr/bin/curl", ["-sS", "-fL", "--retry", "3", "--connect-timeout", "20", "-o", tmp.path, release.url])
        guard code == 0, let got = sha256File(tmp.path), got.lowercased() == release.sha.lowercased() else {
            try? fm.removeItem(at: tmp)
            return false
        }
        let ok = extractDmg(tmp)
        try? fm.removeItem(at: tmp)
        if ok {
            try? release.tag.write(to: tgVersionFile, atomically: true, encoding: .utf8)
            markTgChecked()
        }
        return ok
    }
    private func log(_ msg: String) {
        let ts = DateFormatter.localizedString(from: Date(), dateStyle: .none, timeStyle: .medium)
        DispatchQueue.main.async {
            self.logView.string += "\(ts)  \(msg)\n"
            self.logView.scrollToEndOfDocument(nil)
        }
    }
    private func refresh() {
        DispatchQueue.main.async {
            let ok = self.portOpen(self.tgPort())
            let active = ok || self.tgProcessRunning()
            self.powerRing.active = active
            self.tgDot.set(ok ? P.green : (active ? P.yellow : P.muted))
            self.statusPill.active = active
            self.statusPill.title = active ? (ok ? self.s("Активен","Active") : self.s("Запуск…","Starting…")) : self.s("Выключен","Inactive")
            self.stateLabel.stringValue = active ? (ok ? self.s("Активен","Active") : self.s("Запускается…","Starting…")) : self.s("Выключен","Stopped")
            self.stateLabel.textColor = P.text
            self.subLabel.stringValue = ok ? "TgProxy \(self.linkHost()):\(self.tgPort())" : (active ? self.s("TgProxy запускается…","TgProxy starting…") : self.s("Интеграция с ZapretMac / TgProxy","ZapretMac / TgProxy integration"))
            self.tgStatusLabel.stringValue = ok ? "TgProxy \(self.s("работает на","running on")) \(self.linkHost()):\(self.tgPort())" : (active ? self.s("TgProxy запускается…","TgProxy starting…") : self.s("TgProxy выключен","TgProxy is off"))
            self.tgStatusLabel.textColor = ok ? P.text : P.dim
            self.tgStartButton.updateTitle(self.fm.fileExists(atPath: self.tgBin.path) ? self.s("Запустить","Start") : self.s("Установить","Install"))
            self.appAutoBtn.set(self.fm.fileExists(atPath: self.appPlist.path))
            self.tgAutoBtn.set(self.fm.fileExists(atPath: self.tgPlist.path))
        }
    }
    @objc private func toggleLanguage() {
        lang = (lang == "en") ? "ru" : "en"
        saveState(["lang": lang])
        applyLanguage()
    }
    private func applyLanguage() {
        langSwitch.en = (lang == "en")
        lblStrategy.stringValue = s("Стратегия","Strategy")
        lblChecks.stringValue = s("Проверка доступа","Access check")
        lblSettings.stringValue = s("Настройки","Settings")
        lblSettingsNote.stringValue = s("Стратегия, Game Filter и IPSet настраиваются в ZapretMac", "Strategy, Game Filter and IPSet are configured in ZapretMac")
        lblLog.stringValue = s("Журнал","Log")
        lblAppAuto.stringValue = s("Автозапуск приложения","App autostart")
        lblTgAuto.stringValue = s("Автозапуск TgProxy","TgProxy autostart")
        lblPort.stringValue = s("Порт","Port")
        btnRestart.updateTitle(s("Перезапустить","Restart"))
        btnFolder.updateTitle(s("Папка","Folder"))
        btnApply.updateTitle(s("Применить","Apply"))
        btnCheck.updateTitle(s("Проверить","Check"))
        btnTgSettings.updateTitle(s("Настройки","Settings"))
        btnTgConnect.updateTitle(s("Подключить Telegram","Connect Telegram"))
        btnTgStop.updateTitle(s("Стоп","Stop"))
        btnOpenZapret.updateTitle(s("Открыть ZapretMac","Open ZapretMac"))
        for (name, pair) in checkLabels {
            let txt = pair.1.stringValue
            if txt == "проверка..." || txt == "checking..." { pair.1.stringValue = s("проверка...","checking...") }
            _ = name
        }
        refresh()
    }
    @objc private func runChecks() {
        let map = [("YouTube","youtube.com"),("Discord","discord.com"),("Roblox","roblox.com"),("SoundCloud","soundcloud.com"),("Telegram","telegram.org")]
        for (_, pair) in checkLabels { pair.0.set(P.yellow); pair.1.stringValue = s("проверка...","checking..."); pair.1.textColor = P.dim }
        DispatchQueue.global().async {
            for (n,h) in map {
                let t = Date()
                let ok = self.run("/usr/bin/nc", ["-z", "-G", "2", h, "443"]) == 0
                let ms = Int(Date().timeIntervalSince(t)*1000)
                DispatchQueue.main.async {
                    if let (dot,sl) = self.checkLabels[n] {
                        dot.set(ok ? P.green : P.red)
                        sl.stringValue = ok ? "\(self.s("доступно за","reachable in")) \(ms) ms" : self.s("недоступно","unreachable")
                        sl.textColor = ok ? P.dim : P.redSoft
                    }
                }
            }
            DispatchQueue.main.async { self.log(self.s("Проверка выполнена.", "Checks completed.")) }
        }
    }
    private func tgProcessRunning() -> Bool {
        return run("/usr/bin/pgrep", ["-f", tgBin.path]) == 0
    }
    @discardableResult private func stopTgSync() -> Bool {
        _ = run("/usr/bin/pkill", ["-f", tgBin.path])
        _ = run("/usr/bin/pkill", ["-x", "TgWsProxy"])
        for _ in 0..<20 {
            if !tgProcessRunning() && !portOpen(tgPort()) { return true }
            Thread.sleep(forTimeInterval: 0.25)
        }
        return !tgProcessRunning() && !portOpen(tgPort())
    }
    private func showError(_ message: String) {
        let alert = NSAlert()
        alert.messageText = s("Ошибка", "Error")
        alert.informativeText = message
        alert.addButton(withTitle: "OK")
        alert.runModal()
    }
    @objc private func startTg() {
        ensureTgConfig()
        if installingTg { log(s("Дождитесь завершения операции с TgProxy.", "Wait for the current TgProxy operation.")); return }
        if !fm.fileExists(atPath: tgBin.path) { installTg(thenStart: true); return }
        if portOpen(tgPort()) || tgProcessRunning() { log(s("TgProxy уже запущен.","TgProxy already running.")); refresh(); return }
        let p = Process(); p.executableURL = tgBin; p.currentDirectoryURL = tgDir
        if !fm.fileExists(atPath: tgLog.path) { fm.createFile(atPath: tgLog.path, contents: nil) }
        if let h = try? FileHandle(forWritingTo: tgLog) { h.seekToEndOfFile(); p.standardOutput = h; p.standardError = h }
        do {
            try p.run()
            log(s("Запуск TgProxy...","Starting TgProxy..."))
            DispatchQueue.main.asyncAfter(deadline: .now()+1){ self.refresh() }
        } catch {
            log(s("Не удалось запустить TgProxy: ", "Could not start TgProxy: ") + error.localizedDescription)
            showError(error.localizedDescription)
        }
    }
    @objc private func stopTg() {
        if installingTg { return }
        DispatchQueue.global().async {
            let ok = self.stopTgSync()
            DispatchQueue.main.async {
                self.log(ok ? self.s("TgProxy остановлен.","TgProxy stopped.") : self.s("TgProxy не удалось остановить.","TgProxy could not be stopped."))
                self.refresh()
            }
        }
    }
    @objc private func restartTg() {
        if installingTg { return }
        if !fm.fileExists(atPath: tgBin.path) { installTg(thenStart: true); return }
        log(s("Перезапуск TgProxy...","Restarting TgProxy..."))
        DispatchQueue.global().async {
            let stopped = self.stopTgSync()
            DispatchQueue.main.async {
                if stopped {
                    self.startTg()
                } else {
                    self.log(self.s("Не удалось остановить TgProxy для перезапуска.", "Could not stop TgProxy for restart."))
                    self.refresh()
                }
            }
        }
    }
    private func installTg(thenStart: Bool = false) {
        if installingTg { return }
        installingTg = true
        log(s("Загрузка TgProxy...","Downloading TgProxy..."))
        let wasRunning = tgProcessRunning()
        DispatchQueue.global().async {
            if wasRunning && !self.stopTgSync() {
                DispatchQueue.main.async {
                    self.installingTg = false
                    self.log(self.s("Не удалось остановить запущенный TgProxy.", "Could not stop the running TgProxy."))
                    self.showError(self.s("Сначала остановите TgProxy и повторите установку.", "Stop TgProxy first and try again."))
                    self.refresh()
                }
                return
            }
            guard let release = self.tgRelease(fallback: true) else {
                DispatchQueue.main.async {
                    self.installingTg = false
                    self.log(self.s("Ошибка установки TgProxy.","TgProxy install error."))
                    self.showError(self.s("Не удалось получить информацию о релизе TgProxy.", "Could not get TgProxy release information."))
                    if wasRunning { self.startTg() }
                }
                return
            }
            let ok = self.downloadAndInstall(release)
            DispatchQueue.main.async {
                self.installingTg = false
                self.log(ok ? self.s("TgProxy установлен.","TgProxy installed.") : self.s("Ошибка установки TgProxy.","TgProxy install error."))
                self.refresh()
                if ok && (wasRunning || thenStart) {
                    self.startTg()
                } else if wasRunning && !ok {
                    self.startTg()
                }
                if !ok { self.showError(self.s("Не удалось установить TgProxy. Проверьте подключение и контрольную сумму.", "Could not install TgProxy. Check the connection and checksum.")) }
            }
        }
    }
    private func extractDmg(_ dmg: URL) -> Bool {
        let mnt = URL(fileURLWithPath: NSTemporaryDirectory()).appendingPathComponent("tgws-\(UUID().uuidString)")
        try? fm.createDirectory(at: mnt, withIntermediateDirectories: true)
        guard run("/usr/bin/hdiutil", ["attach", dmg.path, "-nobrowse","-quiet","-mountpoint",mnt.path]) == 0 else {
            try? fm.removeItem(at: mnt)
            return false
        }
        defer { _ = run("/usr/bin/hdiutil", ["detach", mnt.path, "-quiet"]); try? fm.removeItem(at: mnt) }
        var appURL: URL?
        if let e = fm.enumerator(at: mnt, includingPropertiesForKeys: nil) {
            for case let u as URL in e {
                if u.pathExtension.lowercased() == "app" && u.lastPathComponent.lowercased().contains("proxy") {
                    appURL = u
                    break
                }
            }
        }
        guard let app = appURL else { return false }
        let exeName = (Bundle(url: app)?.object(forInfoDictionaryKey: "CFBundleExecutable") as? String) ?? "TgWsProxy"
        let srcExe = app.appendingPathComponent("Contents/MacOS/\(exeName)")
        guard fm.fileExists(atPath: srcExe.path) else { return false }
        let staged = tgDir.appendingPathComponent("TgWsProxy.new.app", isDirectory: true)
        try? fm.removeItem(at: staged)
        do { try fm.copyItem(at: app, to: staged) } catch { return false }
        let stagedExe = staged.appendingPathComponent("Contents/MacOS/\(exeName)")
        guard fm.fileExists(atPath: stagedExe.path) else {
            try? fm.removeItem(at: staged)
            return false
        }
        try? fm.setAttributes([.posixPermissions: 0o755], ofItemAtPath: stagedExe.path)
        try? fm.removeItem(at: tgApp)
        do { try fm.moveItem(at: staged, to: tgApp) } catch {
            try? fm.removeItem(at: staged)
            return false
        }
        let destExe = tgApp.appendingPathComponent("Contents/MacOS/\(exeName)")
        guard fm.fileExists(atPath: destExe.path) else { return false }
        let legacy = tgDir.appendingPathComponent("tg-ws-proxy")
        try? fm.removeItem(at: legacy)
        return true
    }
    @objc private func saveTgPort() {
        ensureTgConfig()
        let text = tgPortField.stringValue.trimmingCharacters(in: .whitespacesAndNewlines)
        guard let p = Int(text), p >= 1, p <= 65535 else {
            log(s("Неверный порт TgProxy.", "Invalid TgProxy port."))
            tgPortField.stringValue = "\(tgPort())"
            return
        }
        let old = tgPort()
        if p == old { refresh(); return }
        let wasRunning = portOpen(old) || tgProcessRunning()
        var cfg = tgConfig()
        cfg["port"] = p
        guard saveTgConfig(cfg) else {
            log(s("Не удалось сохранить настройки TgProxy.", "Could not save TgProxy settings."))
            showError(s("Не удалось сохранить настройки TgProxy.", "Could not save TgProxy settings."))
            return
        }
        tgPortField.stringValue = "\(p)"
        log("\(s("Порт TgProxy","TgProxy port")): \(p)")
        if wasRunning { restartTg() } else { refresh() }
    }
    @objc private func openTgSettings() {
        ensureTgConfig()
        var cfg = tgConfig()
        let alert = NSAlert()
        alert.messageText = s("Настройки TgProxy", "TgProxy settings")
        alert.informativeText = s("Подключение и производительность", "Connection and performance")
        let acc = NSView(frame: NSRect(x: 0, y: 0, width: 320, height: 150))
        func row(_ y: CGFloat, _ title: String, _ key: String, _ def: Any) -> NSTextField {
            let l = NSTextField(labelWithString: title); l.frame = NSRect(x: 0, y: y, width: 140, height: 20); acc.addSubview(l)
            let v = "\(cfg[key] ?? def)"
            let f = NSTextField(string: v); f.frame = NSRect(x: 150, y: y-2, width: 140, height: 22); acc.addSubview(f); return f
        }
        let fPort = row(120, s("Порт","Port"), "port", 1443)
        let fHost = row(90, "Host", "host", "127.0.0.1")
        let fPool = row(60, s("Пул","Pool"), "pool_size", 4)
        let fBuf = row(30, s("Буфер (КБ)","Buffer (KB)"), "buf_kb", 256)
        let fLog = row(0, s("Лог (МБ)","Log (MB)"), "log_max_mb", 5)
        alert.accessoryView = acc
        alert.addButton(withTitle: s("Сохранить","Save"))
        alert.addButton(withTitle: s("Отмена","Cancel"))
        let resp = alert.runModal()
        if resp == .alertFirstButtonReturn {
            guard let port = Int(fPort.stringValue.trimmingCharacters(in: .whitespacesAndNewlines)), port >= 1, port <= 65535,
                  let pool = Int(fPool.stringValue.trimmingCharacters(in: .whitespacesAndNewlines)), pool >= 0, pool <= 1024,
                  let buf = Int(fBuf.stringValue.trimmingCharacters(in: .whitespacesAndNewlines)), buf >= 4, buf <= 1048576,
                  let logMb = Int(fLog.stringValue.trimmingCharacters(in: .whitespacesAndNewlines)), logMb >= 1, logMb <= 1024 else {
                log(s("Проверьте числовые значения.", "Check the numeric values."))
                showError(s("Проверьте числовые значения.", "Check the numeric values."))
                return
            }
            let host = fHost.stringValue.trimmingCharacters(in: .whitespacesAndNewlines)
            let newHost = host.isEmpty ? "127.0.0.1" : host
            let oldPort = tgPort()
            let oldHost = tgHost()
            let oldPool = cfg["pool_size"] as? Int ?? 4
            let oldBuf = cfg["buf_kb"] as? Int ?? 256
            let oldLog = cfg["log_max_mb"] as? Int ?? 5
            let changed = port != oldPort || newHost != oldHost || pool != oldPool || buf != oldBuf || logMb != oldLog
            let wasRunning = portOpen(oldPort) || tgProcessRunning()
            cfg["port"] = port
            cfg["host"] = newHost
            cfg["pool_size"] = pool
            cfg["buf_kb"] = buf
            cfg["log_max_mb"] = logMb
            guard saveTgConfig(cfg) else {
                log(s("Не удалось сохранить настройки TgProxy.", "Could not save TgProxy settings."))
                showError(s("Не удалось сохранить настройки TgProxy.", "Could not save TgProxy settings."))
                return
            }
            tgPortField.stringValue = "\(port)"
            log(s("Настройки TgProxy сохранены.","TgProxy settings saved."))
            if changed && wasRunning { restartTg() } else { refresh() }
        }
    }
    @objc private func toggleTgAutostart() {
        let label = "com.flowseal.tg-ws-proxy"
        if fm.fileExists(atPath: tgPlist.path) {
            _ = run("/bin/launchctl", ["unload", tgPlist.path])
            try? fm.removeItem(at: tgPlist)
        } else {
            guard fm.fileExists(atPath: tgBin.path) else {
                log(s("Сначала установите TgProxy.", "Install TgProxy first."))
                refresh()
                return
            }
            let plist = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<!DOCTYPE plist PUBLIC \"-//Apple//DTD PLIST 1.0//EN\" \"http://www.apple.com/DTDs/PropertyList-1.0.dtd\">\n<plist version=\"1.0\"><dict><key>Label</key><string>\(label)</string><key>ProgramArguments</key><array><string>\(tgBin.path)</string></array><key>RunAtLoad</key><true/><key>KeepAlive</key><false/></dict></plist>"
            do {
                try fm.createDirectory(at: tgPlist.deletingLastPathComponent(), withIntermediateDirectories: true)
                try plist.write(to: tgPlist, atomically: true, encoding: .utf8)
            } catch {
                log(error.localizedDescription)
                showError(error.localizedDescription)
                refresh()
                return
            }
            _ = run("/bin/launchctl", ["load", tgPlist.path])
            if run("/bin/launchctl", ["list", label]) != 0 {
                try? fm.removeItem(at: tgPlist)
                log(s("Не удалось включить автозапуск TgProxy.", "Could not enable TgProxy autostart."))
            }
        }
        refresh()
    }
    @objc private func toggleAppAutostart() {
        let label = "io.github.wnadiee.zapretcontrol"
        if fm.fileExists(atPath: appPlist.path) {
            _ = run("/bin/launchctl", ["unload", appPlist.path])
            try? fm.removeItem(at: appPlist)
        } else {
            guard let exe = Bundle.main.executablePath else {
                log(s("Не удалось определить путь приложения.", "Could not determine the application path."))
                refresh()
                return
            }
            let plist = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<!DOCTYPE plist PUBLIC \"-//Apple//DTD PLIST 1.0//EN\" \"http://www.apple.com/DTDs/PropertyList-1.0.dtd\">\n<plist version=\"1.0\"><dict><key>Label</key><string>\(label)</string><key>ProgramArguments</key><array><string>\(exe)</string></array><key>RunAtLoad</key><true/></dict></plist>"
            do {
                try fm.createDirectory(at: appPlist.deletingLastPathComponent(), withIntermediateDirectories: true)
                try plist.write(to: appPlist, atomically: true, encoding: .utf8)
                log(s("Автозапуск приложения включён.", "App autostart enabled."))
            } catch {
                log(error.localizedDescription)
                showError(error.localizedDescription)
            }
        }
        refresh()
    }
    @objc private func openZapretMac() {
        for c in ["/Applications/ZapretMac.app", fm.homeDirectoryForCurrentUser.appendingPathComponent("Applications/ZapretMac.app").path] where fm.fileExists(atPath: c) { NSWorkspace.shared.open(URL(fileURLWithPath: c)); return }
        if let u = URL(string:"https://github.com/Flowseal/zapret-mac-discord-youtube/releases/latest") { NSWorkspace.shared.open(u) }
    }
    @objc private func openLists() {
        let d = fm.homeDirectoryForCurrentUser.appendingPathComponent("Library/Application Support/ZapretMac/lists")
        if fm.fileExists(atPath: d.path) { NSWorkspace.shared.open(d) } else { log(s("Папка ZapretMac не найдена.","ZapretMac folder not found.")) }
    }
    @objc private func connectTelegram() {
        guard portOpen(tgPort()) else { log(s("Сначала запустите TgProxy.","Start TgProxy first.")); return }
        guard let rawSecret = tgSecret() else {
            log(s("Секрет TgProxy ещё не создан. Запустите прокси и повторите.", "TgProxy secret is not ready. Start the proxy and try again."))
            return
        }
        let secret = (rawSecret.count == 32 && !rawSecret.hasPrefix("dd")) ? "dd" + rawSecret : rawSecret
        let url = "tg://proxy?server=\(linkHost())&port=\(tgPort())&secret=\(secret)"
        if let u = URL(string: url) {
            NSWorkspace.shared.open(u)
            log(s("Открываю подключение в Telegram...","Opening Telegram connection..."))
        } else {
            log(s("Не удалось собрать ссылку Telegram.", "Could not build the Telegram link."))
        }
    }
    private func checkTgUpdate() {
        guard fm.fileExists(atPath: tgBin.path), tgCheckDue(), !installingTg else { return }
        installingTg = true
        DispatchQueue.global().async {
            guard let release = self.tgRelease(fallback: false) else {
                DispatchQueue.main.async { self.installingTg = false }
                return
            }
            if self.tgInstalledVersion() == release.tag {
                self.markTgChecked()
                DispatchQueue.main.async { self.installingTg = false }
                return
            }
            let wasRunning = self.tgProcessRunning()
            if wasRunning && !self.stopTgSync() {
                DispatchQueue.main.async {
                    self.installingTg = false
                    self.log(self.s("Не удалось остановить запущенный TgProxy.", "Could not stop the running TgProxy."))
                    self.refresh()
                }
                return
            }
            let ok = self.downloadAndInstall(release)
            DispatchQueue.main.async {
                self.installingTg = false
                self.log(ok ? self.s("TgProxy обновлён до ", "TgProxy updated to ") + release.tag + "." : self.s("Не удалось обновить TgProxy.", "Could not update TgProxy."))
                self.refresh()
                if wasRunning { self.startTg() }
            }
        }
    }
}
