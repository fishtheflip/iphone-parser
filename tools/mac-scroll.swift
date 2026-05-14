import CoreGraphics
import Foundation

let args = CommandLine.arguments.dropFirst()

guard args.count >= 3,
      let x = Double(args[args.startIndex]),
      let y = Double(args[args.index(args.startIndex, offsetBy: 1)]),
      let delta = Int32(args[args.index(args.startIndex, offsetBy: 2)]) else {
    fputs("Usage: swift tools/mac-scroll.swift <x> <y> <delta>\n", stderr)
    exit(2)
}

let point = CGPoint(x: x, y: y)

if let move = CGEvent(mouseEventSource: nil, mouseType: .mouseMoved, mouseCursorPosition: point, mouseButton: .left) {
    move.post(tap: .cghidEventTap)
}

if let event = CGEvent(
    scrollWheelEvent2Source: nil,
    units: .pixel,
    wheelCount: 1,
    wheel1: delta,
    wheel2: 0,
    wheel3: 0
) {
    event.location = point
    event.post(tap: .cghidEventTap)
} else {
    fputs("Failed to create scroll event\n", stderr)
    exit(1)
}
