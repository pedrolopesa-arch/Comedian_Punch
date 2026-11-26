# COMEDIAN PUNCH 🥊🎭
*(Anteriormente Punch-Out dos Comediantes)*

Um jogo estilo arcade retrô inspirado no clássico *Punch-Out!!*, desenvolvido em **Python 3** e **Pygame**. Enfrente caricaturas bem-humoradas e originais inspiradas em grandes nomes da comédia brasileira, culminando na épica batalha de duas fases contra o lendário chefe final **Rei Whind** (inspirado em Whindersson Nunes)!

> **Nota de Desenvolvimento:** Todos os gráficos (sprites em pixel art) e áudios (efeitos sonoros e trilhas sonoras em onda quadrada chiptune) são **100% sintetizados por código**. Nenhuma mídia ou arquivo externo protegido é baixado, garantindo total conformidade de direitos autorais e independência de assets.

---

## 🚀 Como Instalar e Rodar

### Pré-requisitos
- **Python 3.10+** instalado no sistema.

### Passo a passo
1. Clone ou acesse a pasta do repositório:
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

4. Executar simulação automatizada sem janela (Modo Headless / Testes):
```bash
python simular.py
```

---

## 🎮 Controles

### No Menu Inicial (Tela de Abertura)
- **W / S** ou **Setas Cima / Baixo**: Navegar entre as opções (*START* / *CONTROLES* / *SAIR*).
- **ENTER** ou **ESPAÇO**: Confirmar seleção.
- **ESC**: Exibe confirmação de saída (*SAIR DO JOGO? S/N*).
- **Clique com o Botão Esquerdo do Mouse**: Também navega e seleciona opções diretamente.
- **F11**: Alternar modo Tela Cheia / Janela redimensionável.

### Na Tela de Controles
- **ESC**, **ENTER**, **ESPAÇO** ou clique no botão **VOLTAR**: Retorna à tela de abertura.

### Durante a Provocação no Ringue (Taunt)
- **ESPAÇO no '!' da provocação = responder e ganhar vantagem**:
  - Pressionar no momento exato (janela ativa): **+10 ou +15 de vida** (máx 100), atrasa o 1º ataque do adversário e aciona aplausos e risadas da plateia.
  - Pressionar antes do '!': **CEDO DEMAIS!** (sem bônus e soco travado por 0,5s no início).
  - Sem pressionar: combate inicia normalmente.
- **ENTER**: Pular provocação após 1 segundo (sem bônus).

### No Combate
- **A / D** ou **Setas Esquerda / Direita**: Desviar lateralmente.
  - Soco vindo da esquerda (◄) ➔ Esquive para a Direita (**D**).
  - Soco vindo da direita (►) ➔ Esquive para a Esquerda (**A**).
- **S** ou **Seta para Baixo**: Abaixar (esquiva de soco alto ▼).
- **W** ou **Seta para Cima**: Pular (esquiva de soco baixo ▲).
- **ESPAÇO** ou **J**: Desferir soco (apenas quando o oponente estiver em recuperação/vulnerável com estrelas girando!).
- **P**: Pausar a partida / Retomar combate.
- **M**: Ligar / Desligar o áudio (Modo Mudo).
- **+** ou **-**: Aumentar / Diminuir o volume do jogo.
- **ESC**: Retornar ao Menu Principal (na tela de pausa, derrota ou vitória).
- **R**: Reiniciar após nocaute ou vitória.

---

## 🥊 Os 3 Lutadores e a Ordem dos Combates

A campanha oficial é composta exclusivamente por **3 combates sucessivos**, em ordem crescente de desafio:

| Luta | Lutador | Inspiração | Golpes e Distribuição | Fraqueza Principal | Provocação (Taunt) |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | **Seu Porchat** | Fábio Porchat | • Gancho Esquerdo (50%)<br>• Gancho Direito (50%) | Esquivar do Gancho Esquerdo o deixa tonto por 1.7s | Duração: 3.0s \| Janela: 0.9s \| Bônus: +10 HP \| Atraso: 0.0s \| Entrada com bounce e pulinhos |
| **2** | **Mestre Gentili** | Danilo Gentili | • Gancho Esquerdo (35%)<br>• Gancho Direito (35%)<br>• Soco Alto (30%) | Abaixar do Soco Alto o desequilibra por 1.8s | Duração: 3.5s \| Janela: 0.7s \| Bônus: +10 HP \| Atraso: 1.0s \| Deslize lateral e luva apontada |
| **3** | **Rei Whind** *(Chefe Final)* | Whindersson Nunes | **Fase 1 (Vida > 50%):**<br>• Gancho Esquerdo (30%)<br>• Gancho Direito (30%)<br>• Soco Alto (20%)<br>• Soco Baixo (20%)<br><br>**Fase 2 - Modo Piauí (Vida ≤ 50%):**<br>• Gancho Esquerdo (20%)<br>• Gancho Direito (20%)<br>• Soco Alto (30%)<br>• Soco Baixo (30%) | **Fase 1:** Soco Alto (1.5s de tontura)<br>**Fase 2:** Pular do Soco Baixo o trava por 1.6s | Duração: 4.0s \| Janela: 0.5s \| Bônus: +15 HP \| Atraso: 1.0s \| Entrada com holofote e aura pulsante |

> *Nota sobre lutadores extras:* Os dados de "Ventura Veloz" e "Tirulipa Turbo" estão preservados no arquivo `lutadores_extras.py` (lista `LUTADORES_EXTRAS`) para expansões futuras, sem que o jogo principal dependa deles.

---

## 📂 Estrutura Modular do Código

- `main.py`: Loop principal do jogo, máquina de estados (`menu`, `controles`, `intro`, `taunt`, `luta`, `vitoria_round`, `derrota`, `fim`) e tratamento de eventos.
- `telas.py`: Componentes visuais retro reutilizáveis (`Botao`, `desenhar_luva_cursor`, `desenhar_tecla`), renderização da tela de `CONTROLES` com bloco "COMO LUTAR" e a classe `Taunt` (sequência interativa de provocação no ringue).
- `jogador.py`: Mecânica e ações do jogador (vida, esquivas verticais e laterais, socos, penalidade de trava de soco e cooldowns).
- `inimigo.py`: IA e máquina de estados dos oponentes, seleção ponderada de golpes, fraquezas, modo fúria (Fase 2) e aplicação de atraso no primeiro ataque.
- `lutadores.py`: Configurações numéricas, atributos, probabilidades de golpes, falas cômicas e dados da provocação (`taunt`) dos 3 lutadores principais.
- `lutadores_extras.py`: Dados arquivados de lutadores adicionais reservados para versões futuras (não importados na campanha).
- `config.py`: Constantes globais (resolução 800x600, 60 FPS, paleta de cores, `TITULO`, `CREDITOS`, `TAUNT_PULAVEL`).
- `sprites.py`: Geração procedural de pixel art dos personagens, poses de provocação (`intro`, `defesa`), compatibilidade para carregamento automático de assets de taunt externos se disponíveis, e cenário do ringue.
- `audio.py`: Síntese procedural de ondas sonoras PCM (onda quadrada, ruído branco, modulações FM), incluindo efeitos para máquina de escrever (`bip_letra`), remate cômico (`badum_tss`), risadas chiptune, apito de início de luta e acertos/erros de resposta.
- `simular.py`: Script de teste e simulação headless (SDL dummy) cobrindo navegação pelos menus e o ciclo completo de combate pelas 3 lutas e provocações.
