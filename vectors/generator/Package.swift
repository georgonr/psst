// swift-tools-version: 6.0
// PSST (R-2612): emits the cross-platform L2 test vectors from the iOS codecs (run: swift run PsstVectors <out.json>).
import PackageDescription

let c = "/Users/juromucka/Developer/psst-ios-r2612/Components"
let package = Package(
    name: "PsstVectors",
    platforms: [.macOS(.v14)],
    dependencies: [
        .package(path: c + "/PsstRooms"), .package(path: c + "/PsstContent"), .package(path: c + "/PsstTools"),
        .package(path: c + "/PsstOrganize"), .package(path: c + "/PsstHistory"), .package(path: c + "/PsstContacts"),
    ],
    targets: [
        .executableTarget(name: "PsstVectors", dependencies: ["PsstRooms", "PsstContent", "PsstTools", "PsstOrganize", "PsstHistory", "PsstContacts"]),
    ]
)
