# Bola Bumerangue: World Tour

Jogo 2D "run-and-kick" (inspirado em Metal Slug) com futebol arcade. C++17 + Raylib 5.5.
Responda sempre em português.

## Compilar e rodar
    cmake -S . -B build
    cmake --build build --config Release
Executável: `build/Release/bola_bumerangue.exe` (Visual Studio) ou `build/bola_bumerangue`.
A compilação deve continuar sem warnings no nosso código.

## Arquitetura
- `src/StageData.*`: fases, regiões, temas de transmissão, clima e física (orientado a dados).
- `src/Game.cpp`: regras, colisões, passagem de fases. `GameRender.cpp`: HUD e telas.
- `src/Scenery.*`: cenários, clima e filtros. `Roster.h`: elenco.
- `Roster.h`: aparência de cada atleta (`Look`). `Sprites.*`: monta e desenha os sprites por camadas.
  `Creator.*`: editor do craque do usuário (salvo em `craque.txt`, ao lado do executável).
- `tools/exportar_assets.py` e `tools/exportar_craque.py` geram tudo em `assets/`.
- `Backdrop.*`: cenários pintados (`assets/rio`), relevo visual, viagem de bondinho e mapa. `MapScreen.cpp`: tela
  do mapa e resultado. `Progress.*`: medalhas e recordes (`campanha.txt`, ao lado do executável).
- `tools/exportar_rio.py` gera `assets/rio` e `assets/mapa.png` a partir de `previas/pixel/gerar.py`.
- `tools/exportar_salvador.py` gera `assets/salvador`; `tools/exportar_salvador_gente.py` gera a gente da rua,
  os capoeiristas e o mototaxista em `assets/personagens`.
- `tools/exportar_rio_gente.py` gera adversários (`rio_quadra`, `rio_ladeira`, `rio_praia`), crianças, figurantes
  (`rio_povo.png`, uma pessoa por linha) e a polícia. `Kid.*`: crianças da praia.
- `tools/gerar_sons.py` gera `assets/sons` e `assets/musica` (requer numpy e ffmpeg). `Audio.*` só toca os arquivos.
- `Ride.*`: Elevador Lacerda + corrida de mototáxi (entre o Pelourinho e a Fonte Nova).
- `Player`, `Ball`, `Enemy`, `Boss`, `CameraController`, `Particles`, `Audio`, `Input.h`, `Constants.h`.
- A lógica emite sons e efeitos sem depender do teclado; `main.cpp` lê o input.
- `tools/bot.cpp`: bot que joga a campanha inteira (ainda fora do CMake).

## Regras do projeto
- A bola tem 4 estados (NO_PE, VOANDO, NO_CHAO, VOLTANDO). A câmera só avança para a direita,
  com a arena limpa e a bola no pé.
- Manter o design orientado a dados: fase nova = bloco novo em `StageData.cpp`; cidade nova = entrada em `cities()`.
- Profundidade: cada entidade tem `z` (`cfg::Z_MIN`..`Z_MAX`, negativo = fundo). A física vertical continua plana;
  z e ladeira só deslocam o desenho (`Game::lift`). Colisão exige linhas próximas (`cfg::HIT_DEPTH`).
- Não reescrever arquivos que não precisam mudar.
- Atletas sempre com nomes parodiados. Lionel Méci é o boss da Argentina, com a camisa argentina.
- Emissoras fictícias; nunca copiar logos ou identidade de emissoras reais.
- Mudança visual: mostrar imagem ou vídeo e esperar minha aprovação antes de aplicar no jogo.

## Turnê por cidades (decidida em 25/12)
- Foco atual: só o Brasil. Mapa com Rio de Janeiro (aberta), Salvador (aberta) e São Paulo ("EM BREVE").
  As outras fases continuam no código, fora do mapa (F3 em teste).
- Cada cidade tem transporte típico até o estádio: Rio = bondinho, São Paulo = ônibus/táxi, Salvador = mototáxi.
- Rio: cada trecho tem adversários próprios: embaixador (quadra), skatista (ladeira), surfista com prancha (Copacabana).
  A praia é Copacabana. As crianças ficam olhando e, com o craque muito perto, tomam a bola (4 s sem poder chamar);
  antes aparece um aviso (balão com "!", círculo no chão e som). Elas nunca levam dano. Bolada ou carrinho no público: a polícia dá bronca e, na segunda vez, cartão amarelo.
  Polícia só na praia, de quadriciclo (corporação genérica); os adversários por perto disfarçam.
- Cenário limpo: poucos figurantes (um por tela), areia com poucos objetos, sem papel picado no Rio e poucos textos.
- NPCs não podem se repetir: cada adversário do Rio sai de um sorteio sem reposição e cada figurante é único.
- Trilha por lugar: `Area::music` em `StageData.cpp`. Copacabana toca bem baixa, no instante em que o craque pisa na praia.
- Duelo final: o chefão é o GOLEIRO, dentro do gol (barra de energia; cada gol tira 3 e ele defende o que chega na linha
  dele). O ZAGUEIRO fica na frente, trava chutes e dá o bote; cai por 3 s com 3 chutes, BOMBA ou carrinho e nunca é
  derrotado sozinho. BOMBA (segurar J), bicicleta (J no alto do pulo) e fogo derrubam os dois.
  Maracanã: TAFARÉU + DAVI LUIZÃO. O gol é um sprite (`assets/rio/gol.png`, `exportar_rio.py gol`), fora da pintura.
- Mapa aprovado. Conceito de São Paulo: `previas/pixel/11-sao-paulo.png` (aguardando aprovação).
- Salvador: tour do Pelourinho com duração parecida com a do Rio até o bondinho; passa por uma roda de capoeira e
  termina na entrada de cima do Elevador Lacerda. Desce o elevador e vai de garupa no mototáxi (piloto com capacete
  e colete numerado) até a Fonte Nova. Chefão: goleiro DIDÁ + zagueiro DANTÃO.
- Salvador tem capoeirista (devolve o 1º chute normal e fica aberto) e 7 fitinhas (`StageConfig::charms`).

## Direção de arte (decidida em 25/12)
- PIXEL ART em 640x360 (cabe exato em 720p e 1080p), escala sem suavização. A física e as fases
  usam unidades de 480x270 (`cfg::VIEW` converte para pixels).
- Personagens com cabeça grande e rostos engraçados; corpo animado por esqueleto
  (parado, corrida, chute, queda), como em `referencias/px.py`.
- Jogadores escolhíveis: o personagem criado pelo usuário e quatro craques: NEYMARRA JR, CRISTIANO PENALDO, VINICIUS VÉIO,
  ROLANDI (`referencias/sel.py`: caricaturas, expressões normal/esforço/dor, tela de escolha).
  Os demais atletas do `Roster.h` continuam como adversários/bosses.
- Fase Brasil, para a direita, sem cortes: quadra na favela (piso azul, linhas vermelhas,
  paredão alto grafitado, casas empilhadas) -> caminhada curta -> ladeira (sem escada) ->
  praia -> bondinho -> início do campo do Maracanã.
  Cristo pequeno e distante na favela, fora da praia, de perto no voo do bondinho.
  O craque joga descalço e só usa chuteira no Maracanã. No fim da fase faz a sua comemoração.
  Grafites da quadra incluem craques em caricatura.
- Adversários aleatórios com roupa do lugar: favela descalços; praia descalços e sem camisa,
  alguns de regata e chinelo.
- Emissora só como logo pequeno no canto superior direito; placar compacto à esquerda.
