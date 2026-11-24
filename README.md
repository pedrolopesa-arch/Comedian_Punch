# Punch-Out dos Comediantes 🥊🎭

Um jogo estilo arcade retrô inspirado no clássico *Punch-Out!!*, desenvolvido em **Python 3** e **Pygame**. Enfrente caricaturas bem-humoradas e originais inspiradas em grandes nomes da comédia brasileira, culminando na épica batalha de duas fases contra o lendário chefe final **Rei Whind** (inspirado em Whindersson Nunes)!

> **Nota de Desenvolvimento:** Todos os gráficos (sprites em pixel art) e áudios (efeitos sonoros e trilhas sonoras em onda quadrada chiptune) são **100% sintetizados por código**. Nenhuma mídia ou arquivo externo é baixado, garantindo total conformidade de direitos autorais e independência de assets.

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

---

## 🎮 Controles

### No Menu Inicial
- **W / S** ou **Setas Cima / Baixo**: Navegar entre as opções (*JOGAR* / *SAIR*).
- **ENTER** ou **ESPAÇO**: Confirmar seleção.
- **Clique com o Botão Esquerdo do Mouse**: Também funciona para selecionar e clicar nas opções.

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

A campanha é composta por **3 combates sucessivos**, em ordem crescente de desafio:

| Luta | Lutador | Inspiração | Golpes e Distribuição | Fraqueza Principal |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Seu Porchat** | Fábio Porchat | • Gancho Esquerdo (50%)<br>• Gancho Direito (50%) | Esquivar do Gancho Esquerdo o deixa tonto por 1.7s |
| **2** | **Mestre Gentili** | Danilo Gentili | • Gancho Esquerdo (35%)<br>• Gancho Direito (35%)<br>• Soco Alto (30%) | Abaixar do Soco Alto o desequilibra por 1.8s |
| **3** | **Rei Whind** *(Chefe Final)* | Whindersson Nunes | **Fase 1 (Vida > 50%):**<br>• Gancho Esquerdo (30%)<br>• Gancho Direito (30%)<br>• Soco Alto (20%)<br>• Soco Baixo (20%)<br><br>**Fase 2 - Modo Piauí (Vida ≤ 50%):**<br>• Gancho Esquerdo (20%)<br>• Gancho Direito (20%)<br>• Soco Alto (30%)<br>• Soco Baixo (30%) | **Fase 1:** Soco Alto (1.5s de tontura)<br>**Fase 2:** Pular do Soco Baixo o trava por 1.6s |

> *Nota sobre lutadores extras:* Os dados de "Ventura Veloz" e "Tirulipa Turbo" estão preservados no arquivo `lutadores_extras.py` para eventuais expansões futuras.

---

## 📂 Estrutura Modular do Código

- `main.py`: Loop principal do jogo, máquina de estados (`menu`, `intro`, `luta`, `vitoria_round`, `derrota`, `fim`) e menus.
- `jogador.py`: Mecânica e ações do jogador (vida, esquivas verticais e laterais, socos, temporizadores de cooldown e feedback de dano).
- `inimigo.py`: IA e máquina de estados dos oponentes, seleção ponderada de golpes, fraquezas e modo fúria (Fase 2).
- `lutadores.py`: Configurações numéricas, atributos, probabilidades de golpes e falas cômicas dos 3 lutadores principais.
- `lutadores_extras.py`: Dados arquivados de lutadores adicionais reservados para versões futuras.
- `config.py`: Constantes globais (resolução 800x600, 60 FPS, paleta de cores).
- `sprites.py`: Geração procedural de pixel art dos personagens e ringue com `pygame.draw`, ampliação com `pygame.transform.scale` (nearest neighbor), animação senoidal de respiração, tremor de alerta e silhueta de flash branco.
- `audio.py`: Síntese procedural de ondas sonoras PCM (onda quadrada, ruído branco, modulações FM), gerando efeitos de impacto, aviso, gongo de nocaute e trilhas musicais chiptune dinâmicas.
