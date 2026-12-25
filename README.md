# Bola Bumerangue: World Tour

Um "run-and-kick" 2D em pixel art: a ação de Metal Slug, só que com uma bola no lugar da arma.
Chute, puxe a bola de volta e abra caminho da quadra da favela até o gol do Maracanã.
Feito em C++17 com [Raylib](https://www.raylib.com/).

## Veja o jogo em ação

[![Assista ao vídeo do Bola Bumerangue](video/capa.jpg)](video/bola-bumerangue_v07.mp4)

**[Assistir ao vídeo](video/bola-bumerangue_v07.mp4)** (1min40, vertical, com som): a ideia, como o jogo foi feito em C++
com a ajuda do Claude, a criação do craque, o Rio de Janeiro e o chefão.

| | |
|---|---|
| ![Quadra na favela](previas/jogo/19-rio-quadra.png) | ![Praia de Copacabana](previas/jogo/21-copacabana.png) |
| Quadra na favela | Praia de Copacabana |
| ![Roda de capoeira no Pelourinho](previas/jogo/13-roda-de-capoeira.png) | ![Corrida de mototáxi em Salvador](previas/jogo/17-corrida-de-moto.png) |
| Pelourinho | Corrida de mototáxi |
| ![Goleiro no gol do Maracanã](previas/jogo/26-chefao-goleiro-no-gol.png) | ![Mapa da turnê](previas/jogo/4-mapa.png) |
| Duelo final no Maracanã | Mapa da turnê |

## Compilar e jogar

Você precisa de CMake 3.16 ou mais novo, um compilador C++17 e internet na primeira configuração
(a Raylib 5.5 é baixada sozinha se não estiver instalada).

**Windows** (Visual Studio 2019/2022, com "Desenvolvimento para desktop com C++")

    cmake -S . -B build
    cmake --build build --config Release
    build\Release\bola_bumerangue.exe

**Linux** (Ubuntu/Debian)

    sudo apt install build-essential cmake libasound2-dev libx11-dev libxrandr-dev libxi-dev \
        libgl1-mesa-dev libglu1-mesa-dev libxcursor-dev libxinerama-dev libwayland-dev libxkbcommon-dev
    cmake -S . -B build
    cmake --build build -j
    ./build/bola_bumerangue

**macOS**

    cmake -S . -B build
    cmake --build build -j
    ./build/bola_bumerangue

## Controles

| Ação | Tecla |
|---|---|
| Andar para os lados | A / D ou setas |
| Andar para o fundo e para a frente | W / S ou setas |
| Pular (segure para ir mais alto) | Espaço |
| Chutar (com W / S, sai na diagonal) | J ou botão esquerdo |
| BOMBA | segure J até a barra encher e solte |
| Bicicleta | J no alto do pulo |
| Puxar a bola de volta | K, E ou botão direito |
| Carrinho | Shift |
| Pausar | P ou Esc |
| Reiniciar | R |
| Voltar ao mapa (na pausa) | Backspace |
| Pular a viagem | Enter |
| Som | M |
| Tela cheia | F11 |

Para testes: F1 mostra as áreas de colisão, F2 pula de trecho e F3 pula de fase.

## Como se joga

- **Limpe o trecho e siga com a bola no pé.** A câmera só avança assim.
- **Fique na mesma linha para acertar.** Troque de linha para mirar e para desviar.
- **A bola acerta na ida e na volta.** Pegar o mesmo alvo duas vezes dá CRIT.
- **BOMBA e bicicleta** tiram 2 de vida e atravessam os adversários.
- **O combo** dura 3 segundos, multiplica os pontos até x5 e zera se você apanhar.
- **Caixas "?"** quebram com a bola ou com o carrinho e soltam bola de fogo, chute triplo ou energético.

## A turnê

| Cidade | Caminho | Transporte | Chefão |
|---|---|---|---|
| Rio de Janeiro | favela, ladeira, Copacabana, Maracanã | bondinho | Tafaréu, com o zagueiro Davi Luizão |
| Salvador | Pelourinho, roda de capoeira, Elevador Lacerda, Fonte Nova | elevador e mototáxi | Didá, com o zagueiro Dantão |
| São Paulo | em breve | ônibus | |

Cada cidade vale medalha pelos danos que você sofreu: ouro até 3, prata até 7, bronze por terminar.

**Rio de Janeiro**
- Na quadra, o embaixador chuta reto na sua linha: troque de linha, pule ou rebata.
- Na ladeira, os skatistas passam embalados.
- Em Copacabana, a prancha do surfista segura o chute de frente e quebra no terceiro.
- Apareceu um "!" na criança? Saia de perto, ou ela toma a sua bola por 4 segundos.
- Bolada ou carrinho no público chama a polícia: primeiro uma bronca, depois cartão amarelo (-300 pontos).

**Salvador**
- O capoeirista devolve o primeiro chute normal e fica aberto logo depois.
- Junte as 7 fitinhas do tour para ganhar +1 vida e bola de fogo.
- No mototáxi, troque de faixa com W / S. Com 27 das 36 fitinhas, +1 vida.

**Duelo final**
- O chefão é o goleiro, dentro do gol. Cada gol cansa ele; chute longe de onde ele está.
- O zagueiro trava os chutes. Cai por 3 segundos com 3 chutes, uma BOMBA ou um carrinho.
- BOMBA, bicicleta ou bola de fogo no goleiro deixam o gol aberto.

## Craques

Jogue com Neymarra Jr, Cristiano Penaldo, Vinicius Véio ou Rolandi, todos paródias, ou monte o seu:
nome, número, rosto, cabelo, uniforme e comemoração. Na escolha, vá até "SEU CRAQUE" e aperte Enter.

O seu craque fica em `craque.txt`, e as medalhas e recordes em `campanha.txt`, ao lado do executável.

## Por dentro do código

| Quero mexer em... | Arquivo |
|---|---|
| Fases, adversários, clima e trilha de cada lugar | `src/StageData.cpp` |
| Regras, colisões e passagem de fase | `src/Game.cpp` |
| Balanceamento e volume | `src/Constants.h` |
| Adversários | `src/Enemy.cpp` |
| Goleiro, zagueiro e outros chefões | `src/Boss.cpp` |
| Elenco e aparência | `src/Roster.h`, `src/Sprites.cpp` |
| Cenários e viagens | `src/Backdrop.cpp`, `src/Scenery.cpp`, `src/Ride.cpp` |
| Placar, telas e mapa | `src/GameRender.cpp`, `src/MapScreen.cpp` |

Imagens e sons de `assets/` são gerados pelos scripts Python de `tools/` (os sons pedem numpy e ffmpeg; os cenários,
o Microsoft Edge). Só é preciso rodá-los para mudar a arte.
As fases antigas (várzea, Europa e Argentina) continuam no código e abrem com F3.
