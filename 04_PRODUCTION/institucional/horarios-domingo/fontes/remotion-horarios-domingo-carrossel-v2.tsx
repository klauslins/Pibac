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
import { MaskedWords, RollingNumber, aeTracking, ease, tween } from "../../src/fluid";

// Domingo na PIBAC — horários de culto. Story 9:16, 15s. MODELO CARROSSEL.
//
// Página branca com cards arredondados flutuando nela. O branco dos vãos entre
// as fotos é o mesmo da página inteira — não há blocos de fundo, só a linha
// fina que separa a zona das fotos da zona do texto.
//
// As fotos nunca cortam: duas fileiras de cards 3:4 deslizam em sentidos
// opostos, sem parar, do primeiro ao último quadro.
//
// A FAIXA É UM PAINEL ROLANTE. O bloco que sai sobe para fora dela no mesmo
// movimento em que o próximo sobe por baixo, os dois recortados pela borda —
// painel de aeroporto. Não sobra vão em branco entre um horário e outro, e os
// dois textos nunca desenham por cima um do outro.
//
// DIAGRAMAÇÃO: os quatro painéis compartilham uma gramática só —
//   linha de título  →  régua azul  →  linha herói
// Tudo alinhado à esquerda na mesma margem e encostado na base do painel. O
// nome do culto é linha de título em 44px: ele diz O QUE é, e vinha miúdo
// demais ao lado do numeral.
//
// FIO CONDUTOR: o relógio do domingo andando. Um odômetro só, de 0 a 9 na EBD
// e de 9 a 18 no culto, com o carry à vista. Entra já girando — parado ele
// exibiria um horário que não existe.
//
// CONTRASTE (00_BRAND/cores/paleta.md): sobre branco todas as razões sobem.
// Marca sobre branco dá 4,50:1 — passa também em texto normal, não só grande,
// ao contrário dos 3,77:1 que dava sobre areia. Tinta sobre branco, 14,0:1;
// texto suave, 5,09:1. A peça inteira passa em AA.
//
// SEGURANÇA DE ÁREA: os ~250px de baixo do Story são a barra de mensagem do
// Instagram. A informação mora no topo da faixa, nunca embaixo dela.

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
const BRANCO = "#FFFFFF";
const NEUTRA = "#ABB7C4";
const TINTA = "#242D33";
const SUAVE = "#5C727F";

const W = 1080;
const H = 1920;
const FPS = 60;
const TOTAL = 20;
const M = 92;
const EXPANDED = { fontVariationSettings: "'wdth' 125" } as const;

// ── a divisão ──────────────────────────────────────────────────────────────
const CABECA = 210; // cabeçalho azul, assina a peça
const FAIXA = Math.round(H * 0.3); // 576 — os 30% de baixo
const TOPO = H - FAIXA; // 1344
const INFO_TOP = 54;
const ESFUMA = 56; // a altura do esfumado na borda de cima da faixa
const INFO_H = 282; // termina em 1680, acima da UI do Instagram

// ── o carrossel ────────────────────────────────────────────────────────────
const VAO = 18;
const AR = 34; // o ar acima da linha fina — maior que o vão entre cards,
               // senão ela vira só mais um vão e some
const ALTO = TOPO - CABECA - AR;
const ALTURA = (ALTO - 3 * VAO) / 2;
const CARD = Math.round(ALTURA * 0.75); // cards 3:4
const PASSO = CARD + VAO;
const VEL = 3.4; // px/quadro, constante: marquise não acelera nem para

const UM_A = Array.from({ length: 12 }, (_, i) => `c${String(i + 1).padStart(2, "0")}`);
const UM_B = Array.from({ length: 12 }, (_, i) => `c${String(i + 13).padStart(2, "0")}`);
// a tira é dobrada: em 20s o percurso passa do comprimento de uma volta só
const FILA_A = [...UM_A, ...UM_A];
const FILA_B = [...UM_B, ...UM_B];
const TIRA = FILA_A.length * PASSO;

const Fila: React.FC<{ nomes: string[]; y: number; x0: number; sentido: 1 | -1 }> = ({
  nomes,
  y,
  x0,
  sentido,
}) => {
  const frame = useCurrentFrame();
  const x = x0 + sentido * VEL * frame;
  return (
    <div
      style={{
        position: "absolute",
        top: y,
        left: 0,
        height: ALTURA,
        width: TIRA,
        display: "flex",
        gap: VAO,
        transform: `translateX(${x.toFixed(2)}px)`,
      }}
    >
      {nomes.map((n, i) => (
        <Img
          key={`${n}-${i}`}
          src={staticFile(`pibac-domingo/${n}.jpg`)}
          style={{
            width: CARD,
            height: ALTURA,
            objectFit: "cover",
            borderRadius: 30,
            flexShrink: 0,
            // brilho quase natural: aqui a foto não carrega texto nenhum
            filter: "saturate(1) brightness(0.98) contrast(1.04)",
          }}
        />
      ))}
    </div>
  );
};

// ── os painéis ─────────────────────────────────────────────────────────────
const B_EBD = 260;
const B_CULTO = 540;
const B_VERSO = 800;
const B_FECHO = 1030;
const FIM = TOTAL * FPS;
const ROL = 11; // metade do rolo, em quadros

const Painel: React.FC<{
  de: number;
  ate: number;
  fixoNoInicio?: boolean;
  children: React.ReactNode;
}> = ({ de, ate, fixoNoInicio = false, children }) => {
  const frame = useCurrentFrame();
  if (frame < de - ROL - 1 || frame > ate + ROL + 1) return null;
  const entra = fixoNoInicio ? 1 : tween(frame, [de - ROL, de + ROL], [0, 1], ease.glide);
  const sai = ate >= FIM ? 0 : tween(frame, [ate - ROL, ate + ROL], [0, 1], ease.glide);
  const y = (1 - entra) * INFO_H - sai * INFO_H;
  // o fade corre adiantado: zera na metade do percurso, não no fim dele
  const op =
    (fixoNoInicio ? 1 : tween(frame, [de - 4, de + ROL - 2], [0, 1], ease.glide)) *
    (ate >= FIM ? 1 : 1 - tween(frame, [ate - ROL, ate - 2], [0, 1], ease.glide));
  return (
    <div
      style={{
        position: "absolute",
        left: M,
        top: INFO_TOP,
        width: W - 2 * M,
        height: INFO_H,
        display: "flex",
        flexDirection: "column",
        justifyContent: "flex-end",
        transform: `translateY(${y.toFixed(1)}px)`,
        opacity: op,
      }}
    >
      {children}
    </div>
  );
};

// a gramática comum: título → régua → herói
const Titulo: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div
    style={{
      fontFamily: MONT,
      fontWeight: 700,
      fontSize: 42,
      letterSpacing: "0.04em",
      lineHeight: 1.12,
      color: TINTA,
    }}
  >
    {children}
  </div>
);

const Regua: React.FC<{ at: number }> = ({ at }) => {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        width: 124,
        height: 7,
        background: MARCA,
        borderRadius: 999,
        margin: "22px 0 20px",
        transformOrigin: "0% 50%",
        transform: `scaleX(${tween(frame, [at, at + 26], [0, 1], ease.glide).toFixed(3)})`,
      }}
    />
  );
};

const Hora: React.FC<{
  de: number;
  para: number;
  nome: string;
  faixa: string;
  at: number;
}> = ({ de, para, nome, faixa, at }) => (
  <>
    <div style={{ display: "flex", alignItems: "baseline" }}>
      <div
        style={{
          fontFamily: ARCHIVO,
          ...EXPANDED,
          fontWeight: 900,
          fontSize: 150,
          lineHeight: 0.88,
          color: MARCA,
          letterSpacing: "-0.03em",
          display: "flex",
          alignItems: "baseline",
        }}
      >
        {/* entra já girando: parado exibiria um horário que não existe */}
        <RollingNumber from={de} to={para} start={at} duration={46} lead={1.0} />
        <span style={{ fontSize: 128, marginLeft: 4 }}>H</span>
      </div>
      <span
        style={{
          display: "inline-block",
          width: 13,
          height: 13,
          borderRadius: "50%",
          background: MARCA,
          margin: "0 20px 14px 30px",
        }}
      />
      <div style={{ fontFamily: MONT, fontWeight: 500, fontSize: 37, color: SUAVE }}>{faixa}</div>
    </div>
    <Regua at={at + 16} />
    <Titulo>{nome}</Titulo>
  </>
);

export interface SceneProps {}

export const Scene: React.FC<SceneProps> = () => {
  const frame = useCurrentFrame();
  const entra = tween(frame, [0, 26], [0, 1], ease.glide);
  const track = tween(frame, [8, 60], [140, 0], ease.glide);
  const marca = tween(frame, [10, 44], [0, 1], ease.glide);

  return (
    // o fundo é branco: é ele que aparece nos vãos entre os cards
    <AbsoluteFill style={{ backgroundColor: BRANCO }}>
      {/* o carrossel, entre o cabeçalho e a faixa */}
      <div
        style={{ position: "absolute", left: 0, top: CABECA, width: W, height: ALTO, overflow: "hidden" }}
      >
        <Fila nomes={FILA_A} y={VAO} x0={-210} sentido={-1} />
        <Fila nomes={FILA_B} y={VAO * 2 + ALTURA} x0={-(TIRA - 1180)} sentido={1} />
      </div>

      {/* cabeçalho: a marca em azul sobre branco, 4,50:1 */}
      <div
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          width: W,
          height: CABECA,
          background: BRANCO,
          display: "flex",
          alignItems: "center",
          paddingLeft: M,
        }}
      >
        <Img
          src={staticFile("pibac-domingo/logo-marca.svg")}
          style={{
            width: 272,
            opacity: marca,
            transform: `translateY(${((1 - marca) * -14).toFixed(1)}px)`,
          }}
        />
      </div>

      {/* a faixa da informação, que recorta o painel rolante */}
      <div
        style={{
          position: "absolute",
          left: 0,
          top: TOPO,
          width: W,
          height: FAIXA,
          background: BRANCO,
        }}
      >
        {/* o recorte do painel rolante tem a borda de cima esfumada: assim o
            texto que sobe se dissolve na linha em vez de ser cortado nela */}
        <div
          style={{
            position: "absolute",
            inset: 0,
            overflow: "hidden",
            maskImage: `linear-gradient(to bottom, transparent 0px, #000 ${ESFUMA}px)`,
            WebkitMaskImage: `linear-gradient(to bottom, transparent 0px, #000 ${ESFUMA}px)`,
          }}
        >
        <Painel de={0} ate={B_EBD} fixoNoInicio>
          <div
            style={{
              fontFamily: ARCHIVO,
              ...EXPANDED,
              fontWeight: 900,
              fontSize: 126,
              lineHeight: 0.96,
              color: TINTA,
              letterSpacing: aeTracking(track),
            }}
          >
            <MaskedWords
              words={"DOMINGO".split("").map((t) => ({ text: t }))}
              start={14}
              stagger={0.05}
              duration={0.6}
              gap="0.01em"
            />
          </div>
          <Regua at={58} />
          <Titulo>
            <MaskedWords
              words={"DIA DO SENHOR".split(" ").map((t) => ({ text: t }))}
              start={72}
              stagger={0.06}
              duration={0.5}
              gap="0.3em"
            />
          </Titulo>
        </Painel>

        <Painel de={B_EBD} ate={B_CULTO}>
          <Hora
            de={0}
            para={9}
            nome="ESCOLA BÍBLICA DOMINICAL"
            faixa="das 9h às 11h30"
            at={B_EBD - 8}
          />
        </Painel>

        <Painel de={B_CULTO} ate={B_VERSO}>
          <Hora
            de={9}
            para={18}
            nome="CULTO DE CELEBRAÇÃO"
            faixa="das 18h às 20h"
            at={B_CULTO - 8}
          />
        </Painel>

        {/* O versículo, em RA (Almeida Revista e Atualizada), que é a versão
            adotada pela igreja. Redação conferida: "Este é o dia que o SENHOR
            fez; regozijemo-nos e alegremo-nos nele." O nome divino vai em caixa
            alta, como a RA imprime. AGENTS.md §2.10. */}
        <Painel de={B_VERSO} ate={B_FECHO}>
          <div
            style={{
              fontFamily: MONT,
              fontWeight: 600,
              fontSize: 48,
              lineHeight: 1.28,
              color: TINTA,
            }}
          >
            <MaskedWords
              words={"Este é o dia que o SENHOR fez;".split(" ").map((t) => ({ text: t }))}
              start={B_VERSO + 2}
              stagger={0.045}
              duration={0.5}
            />
            <br />
            <MaskedWords
              words={"regozijemo-nos e alegremo-nos".split(" ").map((t) => ({ text: t }))}
              start={B_VERSO + 12}
              stagger={0.045}
              duration={0.5}
            />
            <br />
            <MaskedWords
              words={[{ text: "nele." }]}
              start={B_VERSO + 22}
              duration={0.5}
            />
          </div>
          <Regua at={B_VERSO + 28} />
          <div
            style={{
              fontFamily: MONT,
              fontWeight: 700,
              fontSize: 29,
              letterSpacing: "0.14em",
              color: MARCA,
            }}
          >
            <MaskedWords
              words={[{ text: "SALMO" }, { text: "118.24" }, { text: "·" }, { text: "RA" }]}
              start={B_VERSO + 38}
              stagger={0.07}
              duration={0.5}
              gap="0.4em"
            />
          </div>
        </Painel>

        <Painel de={B_FECHO} ate={FIM}>
          <div
            style={{
              fontFamily: ARCHIVO,
              ...EXPANDED,
              fontWeight: 900,
              fontSize: 72,
              lineHeight: 1.02,
              color: TINTA,
            }}
          >
            TEM LUGAR PRA VOCÊ
          </div>
          <Regua at={B_FECHO + 16} />
          <div style={{ fontFamily: MONT, fontWeight: 500, fontSize: 33, lineHeight: 1.45, color: SUAVE }}>
            <MaskedWords
              words={"Rua Jerivá, nº 5 — Águas Claras".split(" ").map((t) => ({ text: t }))}
              start={B_FECHO + 32}
              stagger={0.04}
              duration={0.46}
            />
            <br />
            <MaskedWords
              words={[{ text: "pibaguasclaras.org.br" }]}
              start={B_FECHO + 54}
              duration={0.5}
            />
          </div>
        </Painel>
        </div>

        {/* a linha fina que separa as fotos do texto — alinhada à margem do
            texto, não sangrada: é régua de diagramação, não borda de bloco.
            Fica FORA do recorte: dentro dele a máscara apagaria ela junto. */}
        <div
          style={{
            position: "absolute",
            left: M,
            top: 0,
            width: W - 2 * M,
            height: 2,
            background: NEUTRA,
            transformOrigin: "0% 50%",
            transform: `scaleX(${entra.toFixed(3)})`,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};

export const calculateMetadata: CalculateMetadataFunction<SceneProps> = async () => ({
  durationInFrames: TOTAL * FPS,
  fps: FPS,
  width: W,
  height: H,
});
