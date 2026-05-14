import CoreGraphics
import Foundation

let args = CommandLine.arguments.dropFirst()

guard args.count >= 2,
      let x = Double(args[args.startIndex]),
      let y = Double(args[args.index(args.startIndex, offsetBy: 1)]) else {
    fputs("Usage: swift tools/mac-click.swift <x> <y> [hold-ms]\n", stderr)
    exit(2)
}

let holdMs = UInt32(args.dropFirst(2).first ?? "80") ?? 80
let source = CGEventSource(stateID: .hidSystemState)
let point = CGPoint(x: x, y: y)

func post(_ type: CGEventType) {
    guard let event = CGEvent(mouseEventSource: source, mouseType: type, mouseCursorPosition: point, mouseButton: .left) else {
        fputs("Failed to create mouse event\n", stderr)
        exit(1)
    }
    event.setIntegerValueField(.mouseEventClickState, value: 1)
    event.post(tap: .cghidEventTap)
}

CGWarpMouseCursorPosition(point)
CGAssociateMouseAndMouseCursorPosition(boolean_t(1))
usleep(80_000)
post(.mouseMoved)
usleep(50_000)
post(.leftMouseDown)
usleep(holdMs * 1_000)
post(.leftMouseUp)
