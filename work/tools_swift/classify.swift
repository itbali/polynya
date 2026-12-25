import Foundation
import SoundAnalysis
import AVFoundation
class Obs: NSObject, SNResultsObserving { var best:[String:Double]=[:]
 func request(_ r: SNRequest, didProduce res: SNResult){ if let c=res as? SNClassificationResult { for k in c.classifications.prefix(12){ best[k.identifier]=max(best[k.identifier] ?? 0,k.confidence) } } } }
for p in CommandLine.arguments.dropFirst(){ do{ let a=try SNAudioFileAnalyzer(url:URL(fileURLWithPath:p)); let r=try SNClassifySoundRequest(classifierIdentifier:.version1); r.windowDuration=CMTimeMakeWithSeconds(1.0,preferredTimescale:48000); r.overlapFactor=0.5
 let o=Obs(); try a.add(r,withObserver:o); a.analyze(); let t=o.best.sorted{$0.value>$1.value}.prefix(9).map{String(format:"%@ %.2f",$0.key,$0.value)}.joined(separator:", "); print((p as NSString).lastPathComponent,"|",t) }catch{ print(p,"ERR",error) } }
