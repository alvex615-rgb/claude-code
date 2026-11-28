# Dom Frasco — vídeos de perfume com HyperFrames

Scripts e dados usados para gerar os vídeos do **Dom Frasco** (formato vertical 9:16,
mais de 1 minuto, narração ElevenLabs, legendas, música original e personagem animado).

Vídeos prontos na raiz do repositório:

| Vídeo | Arquivo |
| --- | --- |
| 5 perfumes noturnos (voz Helton Lucas) | `dom-frasco-final.mp4` |
| 5 perfumes árabes masculinos + abertura do camelo | `dom-frasco-arabes-camelo.mp4` |
| 5 perfumes masculinos de verão + abertura do jetski | `dom-frasco-verao.mp4` |

## Estrutura

```
dom-frasco/
  scripts/        geradores (Python 3 + numpy + ffmpeg)
  dados/<video>/  narrações originais (mp3), tempos das palavras (words/*.json)
                  e o plano de cortes do áudio (audio_*.json)
  projeto-base/   hyperframes.json, package.json, meta.json de um projeto HyperFrames
```

## Como gerar um vídeo (exemplo: verão)

Pré-requisitos: `python3`, `numpy`, `ffmpeg`, Node 22 e o CLI do HyperFrames
(plugin `hyperframes` no Claude Code, ou `npx hyperframes`).

```bash
P=perfumes-verao                       # pasta do projeto HyperFrames
mkdir -p $P/compositions $P/assets
cp dom-frasco/projeto-base/* $P/
cp dom-frasco/dados/verao/audio/*.mp3 $P/assets/

# 1. corta e junta a narração (gera assets/narracao-final.mp3 e o mapa de tempos)
python3 dom-frasco/scripts/build_audio_verao.py $P/assets audio_verao.json

# 2. cenas + Dom Frasco (overlay) + index.html
python3 dom-frasco/scripts/gen_verao.py $P audio_verao.json

# 3. legendas palavra a palavra
python3 -I dom-frasco/scripts/gen_captions.py $P audio_verao.json dom-frasco/dados/verao/words

# 4. abertura (jetski) — desloca o resto do vídeo para depois dela
python3 dom-frasco/scripts/gen_jetski.py $P $P/assets/gag-jetski.mp3 10.0

# 5. música original do tamanho exato do vídeo
TOTAL=$(grep -o 'data-composition-id="main" data-start="0" data-duration="[0-9.]*"' $P/index.html | grep -o '[0-9.]*"$' | tr -d '"')
python3 dom-frasco/scripts/house_synth.py musica.wav $TOTAL
ffmpeg -y -i musica.wav -c:a libmp3lame -b:a 192k $P/assets/musica-verao.mp3

# 6. verificar e renderizar (rodar dentro da pasta do projeto)
cd $P && npx hyperframes check && npx hyperframes render -o ../dom-frasco-verao.mp4
```

Árabes: mesmos passos com `build_audio_arabes.py`, `gen_arabes.py`, `dados/arabes`,
`gen_chase.py <projeto> <projeto>/assets/gag-camelo.mp3 8.3` e `house_synth_hijaz.py`.

Noturnos: `build_audio_helton.py` + `gen_helton.py` + legendas + `house_synth.py` (sem abertura).

`gen_chase.py` e `gen_jetski.py` recusam rodar duas vezes no mesmo `index.html`:
gere a base de novo (passos 2 e 3) antes de refazer a abertura.

## Fazer um vídeo novo

1. **Roteiro + narração** no ElevenLabs (voz *Helton Lucas*, modelo `eleven_v4`, tags como
   `[excited]`, `[playful]`, `[laughs]`). Abertura gravada separada.
2. **Transcrever** cada áudio (ElevenLabs Scribe) e salvar o `words.json` de cada um.
3. Copiar `build_audio_verao.py` e ajustar `SRC` e `PLAN` (onde cortar cada bloco; 1,2 s de
   dança entre perfumes).
4. Copiar `gen_verao.py` e trocar: a lista `PERFUMES` (nome, marca, cores, notas, adjetivos,
   piada e o tempo de cada palavra), os textos de abertura/dica/despedida, os mapas de tempo
   (`V("hello", …)`, `V("intro", …)`, `V("tip", …)`, `L(…)`), o figurino do Dom Frasco no SVG
   e os frascos ilustrados (`bottle(...)`).
5. Seguir os passos acima.

### Cenário ideal de cada perfume

`env_verao.py` desenha o fundo de cada cena de perfume mostrando onde usá-lo (praia, barco,
piscina, escritório, happy hour) e o selo "Ideal: …" (`IDEAL`). Para outro tema, copie o
arquivo, troque os cenários e importe no gerador (`from env_verao import ENV, IDEAL`).
Animações de elementos com posição fixa vão num grupo interno (o GSAP substitui o
`transform` do próprio elemento).

### Fotos reais dos frascos (próximo vídeo)

Para mostrar a foto de cada perfume, use **fotos próprias** dos frascos (ou imagens com
permissão de uso). Coloque em `assets/` e adicione um cartão por perfume na cena `pN`
(entra no anúncio do perfume, sai antes da piada).

## Telemetria

Os comandos foram rodados com `HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1`.
