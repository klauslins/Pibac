import React from "react";
import {
  AbsoluteFill,
  CalculateMetadataFunction,
  Img,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { loadFont as loadArchivo } from "@remotion/google-fonts/Archivo";
import { loadFont as loadMontserrat } from "@remotion/google-fonts/Montserrat";
import {
  Camera,
  Flood,
  Layer,
  MaskedWords,
  RackFocus,
  RollingNumber,
  Stage,
  StreakBlur,
  aeTracking,
  ease,
  tween,
} from "../../src/fluid";

// Domingo na PIBAC — horários de culto. Story 9:16, 15s.
//
// FIO CONDUTOR: o relógio do domingo andando. O número é um só, de ponta a
// ponta — rola de 0 a 9 na EBD e de 9 a 18 no culto, no mesmo odômetro
// (RollingNumber), com a vírgula do carry visível. A peça não mostra dois
// horários: mostra o dia passando entre eles.
//
// MONTAGEM: 15 planos costurados por velocidade, não por corte. Na emenda o
// plano que sai acelera e borra na direção do movimento, o que entra já chega
// andando e desacelera — o olho lê UM movimento (leis de emenda do Cinetic).
// A direção alterna a cada emenda.
//
// FOCO: quando o número rola, a foto vai para fora de foco de verdade
// (RackFocus: duas cópias cruzando, não `filter: blur()` serrilhado do
// Chromium) e volta quando o plano troca. O tipo ganha o quadro sozinho.
//
// VIRADAS: Flood azul da marca saindo do canto, cobrindo e recolhendo — é a
// contração do flood que revela a hora nova.
//
// TIPO: tudo nasce de dentro de máscara e sai por ela. Nada entra em opacidade.

const { fontFamily: ARCHIVO } = loadArchivo("normal", {
  weights: ["700", "900"],
  subsets: ["latin", "latin-ext"],
});
const { fontFamily: MONT } = loadMontserrat("normal", {
  weights: ["500", "600", "700"],
  subsets: ["latin", "latin-ext"],
});

// 00_BRAND/tokens/tokens.json — nenhum hex escrito à mão (AGENTS.md §2.11)
const MARCA = "#007CC2";
const AREIA = "#EFEAE4";
const TINTA = "#242D33";
const BRANCO = "#FFFFFF";

const W = 1080;
const H = 1920;
const FPS = 60;
const TOTAL = 15;
const M = 92;
const EXPANDED = { fontVariationSettings: "'wdth' 125" } as const;

// ── a montagem ─────────────────────────────────────────────────────────────
const B_EBD = 230;
const B_CULTO = 470;
const B_FECHO = 710;
const TRAVA = 796;

// o tipo de cada bloco entra junto com a contração do flood
const T_EBD = B_EBD + 20;
const T_CULTO = B_CULTO + 20;

const PLANOS = [
  "p01", "p02", "p03", "p04", "p05", "p06", // abertura
  "p08", "p09", "p10",                      // EBD
  "p11", "p12", "p13",                      // culto
  "p16", "p17", "p19",                      // fecho
];
const ENTRA = [0, 38, 76, 114, 152, 190, B_EBD, 310, 390, B_CULTO, 550, 630, B_FECHO, 770, TRAVA];
const COSTURA = 15;

const DIRS = [
  { x: -1, y: 0 }, { x: 0, y: -1 }, { x: 1, y: 0 }, { x: -1, y: -0.35 },
  { x: 0, y: 1 }, { x: -1, y: 0 }, { x: 1, y: -0.3 }, { x: -1, y: 0 },
  { x: 0, y: -1 }, { x: 1, y: 0 }, { x: -1, y: -0.4 }, { x: 0, y: 1 },
  { x: -1, y: 0 }, { x: 1, y: 0.3 }, { x: -1, y: 0 },
];

const VIAGEM = 0.085 * W;
const PICO = 120;

const Plano: React.FC<{ i: number }> = ({ i }) => {
  const frame = useCurrentFrame();
  const de = ENTRA[i];
  const ate = i + 1 < ENTRA.length ? ENTRA[i + 1] : TOTAL * FPS + COSTURA;
  const meia = COSTURA / 2;
  if (frame < de - meia || frame > ate + meia) return null;

  const d = DIRS[i % DIRS.length];
  const len = Math.hypot(d.x, d.y) || 1;
  const ux = d.x / len;
  const uy = d.y / len;

  const pIn = tween(frame, [de - meia, de + meia], [0, 1], ease.whip);
  const pOut = tween(frame, [ate - meia, ate + meia], [0, 1], ease.whip);
  const off = VIAGEM * (1 - pIn) - VIAGEM * pOut;

  const sino = (p: number) => 4 * p * (1 - p);
  const vel = PICO * Math.max(sino(pIn), sino(pOut));

  const op = Math.min(
    tween(frame, [de - meia, de + meia * 0.7], [0, 1], ease.glide),
    1 - tween(frame, [ate - meia * 0.7, ate + meia], [0, 1], ease.glide),
  );

  const deriva = tween(
    frame,
    [de - meia, ate + meia],
    i % 2 === 0 ? [1.1, 1.2] : [1.2, 1.1],
    ease.drift,
  );

  return (
    <AbsoluteFill style={{ opacity: op }}>
      <StreakBlur vx={vel * ux} vy={vel * uy} strength={0.1} max={34} active={vel > 2}>
        <AbsoluteFill
          style={{ transform: `translate(${(off * ux).toFixed(2)}px, ${(off * uy).toFixed(2)}px)` }}
        >
          <Img
            src={staticFile(`pibac-domingo/${PLANOS[i]}.jpg`)}
            style={{
              width: W,
              height: H,
              objectFit: "cover",
              transform: `scale(${deriva.toFixed(4)})`,
              filter: "saturate(0.62) brightness(0.82) contrast(1.06)",
            }}
          />
        </AbsoluteFill>
      </StreakBlur>
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(36,45,51,0.32) 0%, rgba(36,45,51,0.04) 30%, rgba(36,45,51,0.56) 62%, rgba(36,45,51,0.88) 100%)",
        }}
      />
    </AbsoluteFill>
  );
};

// uma lombada: sobe até 1 e volta a 0
const lombada = (f: number, de: number, pico: number, fim: number) =>
  Math.min(
    tween(f, [de, pico], [0, 1], ease.glide),
    1 - tween(f, [fim - 24, fim], [0, 1], ease.glide),
  );

const Regua: React.FC<{ at: number; saiEm: number; largura: number; margem?: string }> = ({
  at,
  saiEm,
  largura,
  margem = "28px 0 24px",
}) => {
  const frame = useCurrentFrame();
  const p = tween(frame, [at, at + 28], [0, 1], ease.glide);
  const o = 1 - tween(frame, [saiEm, saiEm + 16], [0, 1], ease.whip);
  return (
    <div
      style={{
        width: largura,
        height: 8,
        background: MARCA,
        borderRadius: 999,
        transformOrigin: "0% 50%",
        transform: `scaleX(${(p * o).toFixed(3)})`,
        margin: margem,
      }}
    />
  );
};

// O bloco da hora. O numeral é odômetro: continua de onde o anterior parou.
const Hora: React.FC<{
  de: number;
  para: number;
  nome: string;
  faixa: string;
  at: number;
  saiEm: number;
}> = ({ de, para, nome, faixa, at, saiEm }) => {
  const frame = useCurrentFrame();
  const chip = tween(frame, [at + 46, at + 70], [0, 1], ease.glide);
  const chipOut = 1 - tween(frame, [saiEm + 6, saiEm + 22], [0, 1], ease.whip);
  const num =
    tween(frame, [at + 10, at + 30], [0, 1], ease.glide) *
    (1 - tween(frame, [saiEm + 4, saiEm + 22], [0, 1], ease.whip));
  return (
    <div style={{ position: "absolute", left: M, bottom: 400, width: W - 2 * M }}>
      <div
        style={{
          fontFamily: MONT,
          fontWeight: 700,
          fontSize: 30,
          letterSpacing: "0.16em",
          color: AREIA,
          marginBottom: 16,
        }}
      >
        <MaskedWords
          words={nome.split(" ").map((t) => ({ text: t }))}
          start={at}
          stagger={0.045}
          duration={0.44}
          exitAt={saiEm}
          gap="0.3em"
        />
      </div>
      <div
        style={{
          display: "flex",
          alignItems: "baseline",
          fontFamily: ARCHIVO,
          ...EXPANDED,
          fontWeight: 900,
          fontSize: 288,
          color: BRANCO,
          letterSpacing: "-0.03em",
          opacity: num,
          transform: `translateY(${((1 - num) * -40).toFixed(1)}px)`,
        }}
      >
        <RollingNumber from={de} to={para} start={at + 10} duration={46} lead={1.0} />
        <span style={{ fontSize: 218, marginLeft: 8, letterSpacing: "-0.02em" }}>H</span>
      </div>
      <Regua at={at + 40} saiEm={saiEm} largura={190} />
      <div
        style={{
          display: "inline-block",
          padding: "14px 32px",
          borderRadius: 999,
          background: MARCA,
          color: BRANCO,
          fontFamily: MONT,
          fontWeight: 700,
          fontSize: 30,
          opacity: chip * chipOut,
          transform: `translateY(${((1 - chip) * 22).toFixed(1)}px)`,
        }}
      >
        {faixa}
      </div>
    </div>
  );
};

export interface SceneProps {}

export const Scene: React.FC<SceneProps> = () => {
  const frame = useCurrentFrame();
  const track = tween(frame, [0, 56], [160, 0], ease.glide);

  // o rack: a foto sai de foco enquanto o número rola, volta quando o plano troca
  const foco = Math.max(
    lombada(frame, T_EBD - 6, T_EBD + 16, T_EBD + 74),
    lombada(frame, T_CULTO - 6, T_CULTO + 16, T_CULTO + 74),
  );

  const fotos = (
    <Layer depth={-50}>
      {PLANOS.map((n, i) => (
        <Plano key={n} i={i} />
      ))}
    </Layer>
  );

  return (
    <Stage base={TINTA} glows={[]} grain={0.05} vignette={0.34} seed="pibac-domingo">
      <Camera
        keys={[
          { frame: 0, z: -26 },
          { frame: B_EBD, z: 8, ry: 0.5 },
          { frame: B_CULTO, z: -12, ry: -0.5 },
          { frame: B_FECHO, z: 18, ry: 0.4 },
          { frame: TOTAL * FPS, z: 0, ry: 0 },
        ]}
        drift={{ amount: 7, rotate: 0.2 }}
      >
        {foco > 0.004 ? (
          <RackFocus t={foco} blur={11} mid>
            {fotos}
          </RackFocus>
        ) : (
          fotos
        )}

        <Layer depth={0}>
          <Img
            src={staticFile("pibac-domingo/logo.svg")}
            style={{
              position: "absolute",
              left: M,
              top: 108,
              width: 320,
              filter: "brightness(0) invert(1)",
              opacity: tween(frame, [12, 48], [0, 0.92], ease.glide),
              transform: `translateY(${((1 - tween(frame, [12, 48], [0, 1], ease.glide)) * -16).toFixed(1)}px)`,
            }}
          />

          {/* 1 — DOMINGO */}
          {frame < B_EBD + 6 && (
            <div style={{ position: "absolute", left: M, bottom: 470, width: W - 2 * M }}>
              <div
                style={{
                  fontFamily: ARCHIVO,
                  ...EXPANDED,
                  fontWeight: 900,
                  fontSize: 146,
                  lineHeight: 0.94,
                  color: BRANCO,
                  letterSpacing: aeTracking(track),
                }}
              >
                <MaskedWords
                  words={"DOMINGO".split("").map((t) => ({ text: t }))}
                  start={10}
                  stagger={0.05}
                  duration={0.6}
                  exitAt={B_EBD - 18}
                  gap="0.01em"
                />
              </div>
              <div
                style={{ fontFamily: MONT, fontWeight: 600, fontSize: 36, color: AREIA, marginTop: 24 }}
              >
                <MaskedWords
                  words={"dois encontros, o dia inteiro".split(" ").map((t) => ({ text: t }))}
                  start={64}
                  stagger={0.055}
                  duration={0.5}
                  exitAt={B_EBD - 14}
                />
              </div>
            </div>
          )}

          {/* 2 — o relógio sai do zero e para nas 9 */}
          {frame >= T_EBD - 4 && frame < B_CULTO + 6 && (
            <Hora
              de={0}
              para={9}
              nome="ESCOLA BÍBLICA DOMINICAL"
              faixa="9h às 11h30"
              at={T_EBD}
              saiEm={B_CULTO - 30}
            />
          )}

          {/* 3 — o mesmo relógio anda das 9 para as 18 */}
          {frame >= T_CULTO - 4 && frame < B_FECHO + 6 && (
            <Hora
              de={9}
              para={18}
              nome="CULTO DE CELEBRAÇÃO"
              faixa="18h às 20h"
              at={T_CULTO}
              saiEm={B_FECHO - 30}
            />
          )}

          {/* 4 — fecho */}
          {frame >= B_FECHO && (
            <div style={{ position: "absolute", left: M, bottom: 376, width: W - 2 * M }}>
              <div
                style={{
                  fontFamily: ARCHIVO,
                  ...EXPANDED,
                  fontWeight: 900,
                  fontSize: 104,
                  lineHeight: 1.02,
                  color: BRANCO,
                }}
              >
                <MaskedWords
                  words={[{ text: "TEM" }, { text: "LUGAR" }]}
                  start={B_FECHO + 10}
                  stagger={0.09}
                  duration={0.6}
                />
                <br />
                <MaskedWords
                  words={[{ text: "PRA" }, { text: "VOCÊ" }]}
                  start={B_FECHO + 28}
                  stagger={0.09}
                  duration={0.6}
                />
              </div>
              <Regua at={TRAVA - 26} saiEm={TOTAL * FPS + 60} largura={96} />
              <div
                style={{
                  fontFamily: MONT,
                  fontWeight: 500,
                  fontSize: 34,
                  lineHeight: 1.45,
                  color: AREIA,
                }}
              >
                <MaskedWords
                  words={"Rua Jerivá, nº 5 — Águas Claras".split(" ").map((t) => ({ text: t }))}
                  start={TRAVA - 16}
                  stagger={0.04}
                  duration={0.46}
                />
                <br />
                <MaskedWords words={[{ text: "pibaguasclaras.org.br" }]} start={TRAVA + 6} duration={0.5} />
              </div>
            </div>
          )}
        </Layer>
      </Camera>

      {/* as viradas: o flood cobre a troca e é a contração dele que revela a hora */}
      <Flood
        at={B_EBD / FPS}
        contractAt={(B_EBD + 14) / FPS}
        duration={0.2}
        origin={{ x: -340, y: H + 260 }}
        color={MARCA}
        zIndex={60}
      />
      <Flood
        at={B_CULTO / FPS}
        contractAt={(B_CULTO + 14) / FPS}
        duration={0.2}
        origin={{ x: W + 340, y: H + 260 }}
        color={MARCA}
        zIndex={60}
      />
    </Stage>
  );
};

export const calculateMetadata: CalculateMetadataFunction<SceneProps> = async () => ({
  durationInFrames: TOTAL * FPS,
  fps: FPS,
  width: W,
  height: H,
});
