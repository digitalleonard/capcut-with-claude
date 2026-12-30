// Cuts the speaker out of each frame with Apple's built-in Vision model (free, local, macOS 12+).
// usage: matte <frames_dir> <masks_dir>
import Foundation
import Vision
import CoreImage
let a = CommandLine.arguments; let fm = FileManager.default
let files = try fm.contentsOfDirectory(atPath: a[1]).filter { $0.hasSuffix(".jpg") }.sorted()
let ctx = CIContext(); let req = VNGeneratePersonSegmentationRequest(); req.qualityLevel = .accurate; req.outputPixelFormat = kCVPixelFormatType_OneComponent8
let handler = VNSequenceRequestHandler()
for f in files { try autoreleasepool {
  guard let img = CIImage(contentsOf: URL(fileURLWithPath: a[1] + "/" + f)) else { return }
  try handler.perform([req], on: img)
  guard let pb = req.results?.first?.pixelBuffer else { return }
  let m = CIImage(cvPixelBuffer: pb); let s = m.transformed(by: .init(scaleX: img.extent.width / m.extent.width, y: img.extent.height / m.extent.height))
  try ctx.writePNGRepresentation(of: s, to: URL(fileURLWithPath: a[2] + "/" + f.replacingOccurrences(of: ".jpg", with: ".png")), format: .L8, colorSpace: CGColorSpace(name: CGColorSpace.linearGray)!)
} }
