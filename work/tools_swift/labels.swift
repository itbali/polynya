import SoundAnalysis
let r=try SNClassifySoundRequest(classifierIdentifier:.version1); print(r.knownClassifications.joined(separator:" "))
