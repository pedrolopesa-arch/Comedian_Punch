# COMEDIAN PUNCH 🥊🎭

Um jogo estilo arcade retrô inspirado no clássico *Punch-Out!!*, desenvolvido em **Python 3** e **Pygame**. Enfrente caricaturas bem-humoradas e originais inspiradas em grandes nomes da comédia brasileira, com animações ricas por quadros, retratos individuais clássicos de apresentação dos adversários e a batalha épica em duas fases contra o lendário chefe final **Rei Whind** (inspirado em Whindersson Nunes)!

---

## 🚀 Como Instalar e Rodar

### Pré-requisitos
- **Python 3.10+** instalado no sistema.

### Passo a passo
1. Acesse a pasta do projeto:
```bash
cd teste-worktree
```

2. Instale as dependências:
```bash
pip install -r requirements.txt
```

3. Inicie o jogo:
```bash
python main.py
```

4. Executar simulação automatizada e testes de animação/fluxo sem janela (Headless):
```bash
python simular.py
```

---

## 🎨 Sistema de Animações e Novos Sprites

Todos os sprites fornecidos no pacote de atualização foram integrados com preservação das proporções originais e canal alfa (transparência):

### 1. Personagem Principal (Jogador)
Carregado a partir de `assets/jogador/` com controle individual de velocidade (FPS) por ação:
- **Idle / Guarda**: ciclo de respiração e postura defensiva em `guarda` (6 quadros, 8 FPS).
- **Agachamento**: esquiva vertical baixa em `agachar` (6 quadros, 12 FPS).
- **Pulo**: esquiva vertical alta em `pulo` (6 quadros, 12 FPS).
- **Esquivas Laterais**: desvios rápidos em `esquiva pra esquerda` e `esquiva direita` (6 quadros cada, 14 FPS).
- **Soco Médio**: golpe direto em `soco meio` (6 quadros, 16 FPS).
- **Soco Alto**: gancho superior em `soco alto` (6 quadros, 16 FPS).
- **Dano**: reação ao impacto recebido em `dano` (6 quadros, 14 FPS, ininterrupto por comandos).
- **Queda**: nocaute ao solo em `queda` (8 quadros, 10 FPS).

### 2. Oponentes e Movimentação Própria
- **Seu Porchat** (`assets/Porchat Sprite/`):
  - Gancho direito (`sprites_gancho_7`, 7 quadros).
  - Gancho esquerdo (`sprites_gancho_esquerda`, 7 quadros).
  - Soco direto (`sprites_soco_8`, 8 quadros).
  - Taunt / provocação com pulinhos e espera (`sprites_taunt_7`, 7 quadros).
- **Mestre Gentili** (`assets/danilo sprite/`):
  - Gancho direito (`sprites_grade_20/linha1_gancho_dir_*`, 4 quadros).
  - Gancho esquerdo (`sprites_grade_20/linha2_gancho_esq_*`, 4 quadros).
  - Soco baixo (`sprites_grade_20/linha4_soco_baixo_*`, 4 quadros).
  - Soco alto (`sprites_grade_20/soco_alto_*`, 4 quadros).
  - Taunt com luva apontada (`sprites_grade_20/linha5_taunt_*`, 4 quadros).
  - Reação / Dano / Tontura (`sprites_reacao_6`, 6 quadros).
  - Queda / Nocaute (`sprites_queda_7`, 7 quadros).
- **Rei Whind** (`assets/wind sprites atualizado/`):
  - Gancho direito (Linha 1, 4 quadros).
  - Gancho esquerdo (Linha 2, 4 quadros).
  - Soco alto (Linha 3, 4 quadros).
  - Queda / Nocaute ao chão (Linha 4, 4 quadros).
  - Soco baixo (Linha 5, 4 quadros).
  - Taunt com holofote e aura (Linha 6, 4 quadros).
  - Reação / Dano / Tontura (`sprites_lutador_amarelo_6`, 6 quadros).

---

## 🌟 Sistema de Apresentação dos Oponentes (Nova Funcionalidade)

Antes de cada luta (e antes da provocação/taunt), é exibida uma **tela de apresentação com o retrato individual em destaque**:
1. **Transição cinematográfica**: fundo do ringue escurecido com faixas gráficas na cor tema do adversário.
2. **Entrada suave do retrato**: slide suave da esquerda com proporção original preservada e moldura arcade.
3. **Identificação e status**: número da luta (ex: `LUTA 1 DE 3` ou `GRANDE FINAL`), nome do lutador em destaque, comediante inspirador e atributos numéricos (HP e dano).
4. **Transição para a arena**: após ~2.8 segundos (ou pressionando `ESPAÇO`/`ENTER`), o jogo transiciona de forma fluida para a arena, onde o oponente entra e executa sua provocação (*taunt*), liberando os controles após a contagem de combate.

### Mapeamento dos Retratos:
- **Seu Porchat**: `assets/retrato sprite/3c025215-21d9-4d03-ae98-d9c539cf1d77.png`
- **Mestre Gentili**: `assets/retrato sprite/Retrato de Boxeador Pixel-Art Retro.png`
- **Rei Whind**: `assets/retrato sprite/4b714241-acd2-4e56-be9a-56bdf5c3a481.png`

---

## 🎮 Controles

### Menus e Apresentações
- **W / S** ou **Setas Cima / Baixo**: Navegar no menu inicial (*START* / *CONTROLES* / *SAIR*).
- **ENTER** ou **ESPAÇO**: Confirmar seleção / Avançar apresentação.
- **ESC**: Confirmação para sair do jogo.
- **F11**: Alternar modo Tela Cheia / Janela redimensionável.

### Provocação no Ringue (Taunt)
- **ESPAÇO no '!'**: responder e ganhar vantagem (+10/+15 HP e atraso no ataque adversário).
- **Pressionar antes do '!'**: penalidade de resposta antecipada (soco travado por 0.5s).
- **ENTER**: pular provocação após 1s.

### No Combate
- **A / D** ou **Setas Esquerda / Direita**: Desviar lateralmente.
- **S** ou **Seta para Baixo**: Abaixar (esquiva de soco alto).
- **W** ou **Seta para Cima**: Pular (esquiva de soco baixo).
- **ESPAÇO** ou **J**: Desferir soco médio ou alto (quando o oponente estiver em recuperação).
- **P**: Pausar a luta.
- **M**: Ligar / Desligar som (Mudo).
- **+** ou **-**: Ajustar volume.
- **ESC**: Retornar ao menu inicial nas telas de pausa, vitória ou derrota.
- **R**: Reiniciar após nocaute ou vitória.

---

## 📂 Arquivos Modificados e Adicionados

- `animacoes.py`: Módulo responsável pelo carregamento em cache, sequenciamento (`AnimacaoSequencia`) e mapeamento dos retratos e sprites dos personagens.
- `jogador.py`: Integração com os 9 conjuntos de frames de animação, controle de estado e proteção contra interrupção de dano/queda.
- `inimigo.py`: Integração com os conjuntos exclusivos de animação de Porchat, Gentili e Whind.
- `sprites.py`: Suporte híbrido ao renderizador de combate (quadros reais de animação com preservação de silhueta e efeitos de flash/aura).
- `telas.py`: Implementação da classe `TelaApresentacao` com animação de entrada do retrato e transição cinematográfica.
- `main.py`: Inclusão do estado `"apresentacao"` antes do `"taunt"`, carregamento do logo oficial em HD e ciclo completo das 3 lutas.
- `simular.py`: Teste de validação headless completo (apresentação, taunts, golpes, animações e nocautes).
- `backup_sprites/`: Cópia de segurança dos arquivos originais antes da reformulação.
