import CoreGraphics
import Foundation

var displayCount: UInt32 = 0
CGGetActiveDisplayList(0, nil, &displayCount)
var displays = Array(repeating: CGDirectDisplayID(), count: Int(displayCount))
CGGetActiveDisplayList(displayCount, &displays, &displayCount)

for display in displays {
    let bounds = CGDisplayBounds(display)
    print("display \(display): x=\(bounds.origin.x), y=\(bounds.origin.y), width=\(bounds.width), height=\(bounds.height)")
}

if let event = CGEvent(source: nil) {
    let location = event.location
    print("mouse: x=\(location.x), y=\(location.y)")
}
