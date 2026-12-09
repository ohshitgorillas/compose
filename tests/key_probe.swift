// Type Compose sequences into an AppKit text view and report what each one inserted (phase 5 D-03).
//
// Reads a JSON array of sequences on stdin and writes a JSON array of the inserted texts, in the
// same order, on stdout. Each sequence is typed as `§` and then its characters, one key-down event
// per character, so the key binding system interprets them against the user's
// Library/KeyBindings/DefaultKeyBinding.dict. That folder is found under CFFIXED_USER_HOME when it
// is set; HOME is ignored, so without the variable this reads the live dict.
//
// Events carry the character with key code 0; capitals and shifted punctuation also carry .shift
// (phase 5 D-01). Each sequence gets a fresh text view, so a dead sequence's leftover state cannot
// reach the next one.
import AppKit

let shifted = Set("~!@#$%^&*()_+{}|:\"<>?")

func type(_ seq: String, into window: NSWindow) -> String {
    let view = NSTextView(frame: NSRect(x: 0, y: 0, width: 400, height: 100))
    window.contentView = view
    window.makeFirstResponder(view)
    for ch in "§" + seq {
        let s = String(ch)
        let flags: NSEvent.ModifierFlags = (ch.isUppercase || shifted.contains(ch)) ? .shift : []
        guard let event = NSEvent.keyEvent(
            with: .keyDown, location: .zero, modifierFlags: flags, timestamp: 0,
            windowNumber: window.windowNumber, context: nil, characters: s,
            charactersIgnoringModifiers: s, isARepeat: false, keyCode: 0)
        else {
            FileHandle.standardError.write("cannot make a key event for \(s)\n".data(using: .utf8)!)
            exit(2)
        }
        view.keyDown(with: event)
    }
    return view.string
}

let input = FileHandle.standardInput.readDataToEndOfFile()
guard let seqs = (try? JSONSerialization.jsonObject(with: input)) as? [String] else {
    FileHandle.standardError.write("stdin is not a JSON array of strings\n".data(using: .utf8)!)
    exit(2)
}

let app = NSApplication.shared
app.setActivationPolicy(.prohibited)
let window = NSWindow(
    contentRect: NSRect(x: 0, y: 0, width: 400, height: 100),
    styleMask: [.titled], backing: .buffered, defer: true)

let results = seqs.map { type($0, into: window) }
let out = try! JSONSerialization.data(withJSONObject: results)
FileHandle.standardOutput.write(out)
FileHandle.standardOutput.write("\n".data(using: .utf8)!)
