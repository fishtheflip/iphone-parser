import CoreGraphics
import Foundation

let args = CommandLine.arguments.dropFirst()

guard args.count >= 4,
      let startX = Double(args[args.startIndex]),
      let startY = Double(args[args.index(args.startIndex, offsetBy: 1)]),
      let endX = Double(args[args.index(args.startIndex, offsetBy: 2)]),
      let endY = Double(args[args.index(args.startIndex, offsetBy: 3)]) else {
    fputs("Usage: swift tools/mac-drag.swift <start-x> <start-y> <end-x> <end-y> [steps]\n", stderr)
    exit(2)
}

let steps = max(6, Int(args.dropFirst(4).first ?? "24") ?? 24)
let source = CGEventSource(stateID: .hidSystemState)
let start = CGPoint(x: startX, y: startY)
let end = CGPoint(x: endX, y: endY)

func post(_ type: CGEventType, at point: CGPoint) {
    guard let event = CGEvent(mouseEventSource: source, mouseType: type, mouseCursorPosition: point, mouseButton: .left) else {
        fputs("Failed to create mouse event\n", stderr)
        exit(1)
    }
    event.post(tap: .cghidEventTap)
}

post(.mouseMoved, at: start)
usleep(80_000)
post(.leftMouseDown, at: start)
usleep(80_000)

for index in 1...steps {
    let t = Double(index) / Double(steps)
    let point = CGPoint(
        x: start.x + (end.x - start.x) * t,
        y: start.y + (end.y - start.y) * t
    )
    post(.leftMouseDragged, at: point)
    usleep(16_000)
}

usleep(80_000)
post(.leftMouseUp, at: end)
