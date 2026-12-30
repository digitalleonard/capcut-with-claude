// Finds the speaker's face in sampled frames with Apple's built-in Vision model (free, local, macOS).
// usage: face <frames_dir>   prints one line per frame: "<file> x y height" as fractions of the frame, y from the top
import Foundation
import Vision
import CoreImage
let dir = CommandLine.arguments[1]
for f in try FileManager.default.contentsOfDirectory(atPath: dir).filter({ $0.hasSuffix(".jpg") }).sorted() { autoreleasepool {
  guard let img = CIImage(contentsOf: URL(fileURLWithPath: dir + "/" + f)) else { return }
  let r = VNDetectFaceRectanglesRequest(); try? VNImageRequestHandler(ciImage: img).perform([r])
  guard let b = r.results?.max(by: { $0.boundingBox.height < $1.boundingBox.height })?.boundingBox else { print(f, "none"); return }
  print(f, String(format: "%.4f %.4f %.4f", b.midX, 1 - b.midY, b.height))
} }
