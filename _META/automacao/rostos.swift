// Detector de rosto nativo do macOS (framework Vision), usado por colagem.py
// para enquadrar sem cortar cabeca.
//
// Compilar:   swiftc -O -o rostos rostos.swift
// Usar:       ./rostos foto1.jpg foto2.jpg ...
//
// Saida, uma linha por foto:
//   <caminho><TAB>x,y,w,h;x,y,w,h...
// Coordenadas NORMALIZADAS (0..1) com origem no CANTO SUPERIOR ESQUERDO —
// o Vision devolve com origem embaixo, a conversao e feita aqui.
// Sem rosto: linha com o caminho e campo vazio. Falha de leitura: "ERRO".

import Foundation
import Vision
import AppKit

for caminho in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: caminho),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        print("\(caminho)\tERRO")
        continue
    }
    let req = VNDetectFaceRectanglesRequest()
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    do { try handler.perform([req]) } catch {
        print("\(caminho)\tERRO")
        continue
    }
    let caixas = (req.results ?? []).map { obs -> String in
        let b = obs.boundingBox                     // origem inferior-esquerda
        let y = 1.0 - b.origin.y - b.size.height    // converte para topo-esquerda
        return String(format: "%.5f,%.5f,%.5f,%.5f", b.origin.x, y, b.size.width, b.size.height)
    }
    print("\(caminho)\t\(caixas.joined(separator: ";"))")
}
