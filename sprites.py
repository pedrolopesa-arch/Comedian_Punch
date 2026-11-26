import os
import math
import random
import pygame
from config import LARGURA, ALTURA, COR_FUNDO, BRANCO, PRETO, CINZA_ESCURO, CINZA_CLARO, VERMELHO_VIDA, VERDE_VIDA, AMARELO_DESTAQUE, AMARELO_VULNERAVEL

# Cache para armazenar os sprites gerados proceduralmente
_CACHE_SPRITES_LUTADORES = {}
_CACHE_SPRITES_JOGADOR = {}

# Paleta base de tons de pele
PELE_CLARA = (245, 195, 160)
PELE_MORENA = (210, 150, 110)
PELE_NEGRA = (140, 90, 60)
PELE_BRANCA_ROSA = (250, 205, 180)


def criar_superficie_pixel(largura=48, altura=64):
    """Cria uma superfície limpa com suporte a transparência para pixel art."""
    return pygame.Surface((largura, altura), pygame.SRCALPHA)


def ampliar_pixel_art(superficie, escala=4):
    """Amplia a superfície preservando as bordas duras de pixel art (nearest-neighbor)."""
    largura = int(superficie.get_width() * escala)
    altura = int(superficie.get_height() * escala)
    return pygame.transform.scale(superficie, (largura, altura))


def criar_sprite_silhueta_branca(superficie):
    """Gera uma versão totalmente branca do sprite para o efeito de flash de dano."""
    silhueta = superficie.copy()
    w, h = silhueta.get_size()
    # Preenche com branco mantendo a máscara alfa
    mascara = pygame.mask.from_surface(superficie)
    surf_branca = pygame.Surface((w, h), pygame.SRCALPHA)
    for x in range(w):
        for y in range(h):
            if mascara.get_at((x, y)):
                surf_branca.set_at((x, y), (255, 255, 255, 240))
    return surf_branca


# -------------------------------------------------------------
# Gerador de Sprites dos Lutadores Oponentes
# -------------------------------------------------------------
def desenhar_lutador_base(nome_lutador, pose="espera"):
    """
    Desenha cada oponente em resolução de pixel art (48x64) com acessórios,
    cabelos, barba e roupas características de cada caricatura.
    """
    surf = criar_superficie_pixel(48, 64)

    # Definição de características caricatas por personagem
    if "Porchat" in nome_lutador:
        tom_pele = PELE_BRANCA_ROSA
        cor_cabelo = (190, 150, 70)  # Loiro dourado
        cor_roupa = (235, 185, 50)    # Terno amarelo marcante
        cor_luvas = (240, 80, 80)
        estilo = "porchat"
    elif "Gentili" in nome_lutador:
        tom_pele = PELE_CLARA
        cor_cabelo = (35, 30, 30)     # Castanho escuro quase preto
        cor_roupa = (45, 65, 110)     # Terno azul escuro formal de talk show
        cor_luvas = (60, 100, 200)
        estilo = "gentili"
    elif "Ventura" in nome_lutador:
        tom_pele = PELE_MORENA
        cor_cabelo = (30, 25, 25)
        cor_roupa = (50, 150, 80)     # Blusa de quebrada verde
        cor_luvas = (40, 170, 90)
        estilo = "ventura"
    elif "Tirulipa" in nome_lutador:
        tom_pele = PELE_MORENA
        cor_cabelo = (210, 170, 70)   # Cabelo espalhafatoso com mechas
        cor_roupa = (210, 60, 60)     # Camisa vermelha chamativa
        cor_luvas = (240, 200, 40)
        estilo = "tirulipa"
    elif "Whind" in nome_lutador:
        tom_pele = PELE_MORENA
        cor_cabelo = (40, 30, 20)     # Cabelo longo ondulado castanho escuro
        cor_roupa = (140, 50, 180)    # Calção de boxeador roxo e ouro, peito tatuado
        cor_luvas = (215, 175, 40)    # Luvas douradas de campeão
        estilo = "whind"
    else:
        tom_pele = PELE_CLARA
        cor_cabelo = (50, 40, 30)
        cor_roupa = (100, 100, 100)
        cor_luvas = (200, 50, 50)
        estilo = "padrao"

    # Posições de referência da cabeça e tronco
    cx = 24
    cabeca_y = 15
    corpo_y = 26

    # Variações de acordo com a pose
    offset_y = 0
    inclinacao_x = 0

    if pose == "aviso":
        offset_y = 1
        inclinacao_x = random.choice([-1, 1])
    elif pose == "golpe":
        offset_y = -2
    elif pose in ("intro", "taunt", "defesa"):
        offset_y = 0
    elif pose == "recuperacao":
        offset_y = 2
    elif pose == "queda":
        offset_y = 14

    cabeca_y += offset_y
    corpo_y += offset_y
    cx += inclinacao_x

    if pose == "queda":
        # Pose de nocaute (tombado para trás)
        # Cabeça caída
        pygame.draw.ellipse(surf, tom_pele, (cx - 10, cabeca_y, 20, 16))
        # Cabelo caído
        pygame.draw.rect(surf, cor_cabelo, (cx - 12, cabeca_y - 2, 24, 7))
        # Olhos em X de nocaute
        surf.set_at((cx - 4, cabeca_y + 6), PRETO)
        surf.set_at((cx - 2, cabeca_y + 8), PRETO)
        surf.set_at((cx - 4, cabeca_y + 8), PRETO)
        surf.set_at((cx - 2, cabeca_y + 6), PRETO)
        surf.set_at((cx + 2, cabeca_y + 6), PRETO)
        surf.set_at((cx + 4, cabeca_y + 8), PRETO)
        surf.set_at((cx + 2, cabeca_y + 8), PRETO)
        surf.set_at((cx + 4, cabeca_y + 6), PRETO)
        # Tronco caído
        pygame.draw.rect(surf, cor_roupa, (cx - 14, corpo_y, 28, 16), border_radius=4)
        # Braços caídos para os lados
        pygame.draw.rect(surf, cor_luvas, (cx - 20, corpo_y + 10, 8, 8), border_radius=3)
        pygame.draw.rect(surf, cor_luvas, (cx + 12, corpo_y + 10, 8, 8), border_radius=3)
        return surf

    # 1. TRONCO / PEITORAL / ROUPA
    if estilo == "whind":
        # Sem camisa, peitoral à mostra com tatuagens
        pygame.draw.rect(surf, tom_pele, (cx - 13, corpo_y, 26, 22), border_radius=4)
        # Tatuagens no peitoral
        pygame.draw.line(surf, (100, 70, 50), (cx - 8, corpo_y + 4), (cx - 2, corpo_y + 9), 1)
        pygame.draw.line(surf, (100, 70, 50), (cx + 2, corpo_y + 9), (cx + 8, corpo_y + 4), 1)
        pygame.draw.line(surf, (100, 70, 50), (cx - 5, corpo_y + 13), (cx + 5, corpo_y + 13), 1)
        # Calção de boxe roxo e dourado
        pygame.draw.rect(surf, cor_roupa, (cx - 14, corpo_y + 19, 28, 12), border_radius=2)
        pygame.draw.rect(surf, (240, 200, 50), (cx - 14, corpo_y + 18, 28, 3))  # Cinto de ouro
    elif estilo == "gentili":
        # Terno formal de apresentador com gravata
        pygame.draw.rect(surf, cor_roupa, (cx - 14, corpo_y, 28, 24), border_radius=4)
        # Camisa branca interna e gravata vermelha/preta
        pygame.draw.polygon(surf, BRANCO, [(cx - 4, corpo_y), (cx + 4, corpo_y), (cx, corpo_y + 10)])
        pygame.draw.line(surf, (180, 40, 40), (cx, corpo_y + 3), (cx, corpo_y + 14), 2)
    elif estilo == "porchat":
        # Terno amarelo extravagante com colarinho branco
        pygame.draw.rect(surf, cor_roupa, (cx - 14, corpo_y, 28, 24), border_radius=4)
        pygame.draw.polygon(surf, BRANCO, [(cx - 5, corpo_y), (cx + 5, corpo_y), (cx, corpo_y + 8)])
        pygame.draw.line(surf, (200, 150, 30), (cx, corpo_y + 8), (cx, corpo_y + 24), 1)
    elif estilo == "ventura":
        # Camiseta de quebrada verde com corrente dourada
        pygame.draw.rect(surf, cor_roupa, (cx - 14, corpo_y, 28, 24), border_radius=3)
        # Corrente dourada estilosa
        pygame.draw.arc(surf, (230, 190, 40), (cx - 7, corpo_y + 2, 14, 10), 3.14, 6.28, 2)
    elif estilo == "tirulipa":
        # Camisa espalhafatosa vermelha com estampas
        pygame.draw.rect(surf, cor_roupa, (cx - 14, corpo_y, 28, 24), border_radius=4)
        # Estampas coloridas
        pygame.draw.circle(surf, (250, 220, 50), (cx - 6, corpo_y + 8), 2)
        pygame.draw.circle(surf, (250, 220, 50), (cx + 6, corpo_y + 14), 2)

    # 2. CABEÇA E PESCOÇO
    pygame.draw.rect(surf, tom_pele, (cx - 4, cabeca_y + 11, 8, 4))  # Pescoço
    pygame.draw.ellipse(surf, tom_pele, (cx - 10, cabeca_y - 2, 20, 16))  # Cabeça

    # 3. CABELO E ACESSÓRIOS DA CABEÇA
    if estilo == "porchat":
        # Topete loiro elegante penteado para o lado
        pygame.draw.ellipse(surf, cor_cabelo, (cx - 11, cabeca_y - 7, 22, 10))
        pygame.draw.polygon(surf, cor_cabelo, [(cx - 9, cabeca_y - 2), (cx + 10, cabeca_y - 6), (cx + 12, cabeca_y)])
    elif estilo == "gentili":
        # Cabelo preto com topete e costeletas
        pygame.draw.ellipse(surf, cor_cabelo, (cx - 11, cabeca_y - 7, 22, 9))
        pygame.draw.rect(surf, cor_cabelo, (cx - 11, cabeca_y - 1, 3, 7))  # Costeleta esq
        pygame.draw.rect(surf, cor_cabelo, (cx + 8, cabeca_y - 1, 3, 7))   # Costeleta dir
        # Barba por fazer / cavanhaque
        pygame.draw.rect(surf, (50, 45, 45), (cx - 4, cabeca_y + 9, 8, 3))
    elif estilo == "ventura":
        # Boné característico virado para frente com aba reta
        pygame.draw.ellipse(surf, (30, 30, 40), (cx - 11, cabeca_y - 7, 22, 9))  # Copa do boné
        pygame.draw.rect(surf, (20, 20, 25), (cx - 12, cabeca_y - 1, 24, 3))     # Aba reta
    elif estilo == "tirulipa":
        # Cabelo arrepiado espalhafatoso com pontas loiras
        pygame.draw.polygon(surf, cor_cabelo, [
            (cx - 10, cabeca_y - 2), (cx - 8, cabeca_y - 9),
            (cx - 3, cabeca_y - 4), (cx, cabeca_y - 11),
            (cx + 4, cabeca_y - 4), (cx + 9, cabeca_y - 9),
            (cx + 10, cabeca_y - 2)
        ])
    elif estilo == "whind":
        # Cabelo longo ondulado caindo nos ombros + faixa vermelha de treino/campeão
        pygame.draw.ellipse(surf, cor_cabelo, (cx - 13, cabeca_y - 6, 26, 12))
        pygame.draw.rect(surf, cor_cabelo, (cx - 13, cabeca_y + 1, 4, 12))  # Cacho esquerdo
        pygame.draw.rect(surf, cor_cabelo, (cx + 9, cabeca_y + 1, 4, 12))   # Cacho direito
        # Faixa de cabeça vermelha de guerreiro/boxeador
        pygame.draw.rect(surf, (220, 40, 40), (cx - 11, cabeca_y - 2, 22, 3))
        # Mini coroa ou detalhe dourado na faixa
        pygame.draw.rect(surf, (255, 215, 0), (cx - 2, cabeca_y - 4, 4, 3))

    # 4. ROSTO E EXPRESSÕES FACIAIS
    if pose == "recuperacao":
        # Olhos tontos (linhas ou espirais) e boca aberta
        surf.set_at((cx - 4, cabeca_y + 4), PRETO)
        surf.set_at((cx - 3, cabeca_y + 3), PRETO)
        surf.set_at((cx + 4, cabeca_y + 4), PRETO)
        surf.set_at((cx + 3, cabeca_y + 5), PRETO)
        # Boca aberta em "O" atordoado
        pygame.draw.ellipse(surf, (150, 40, 40), (cx - 3, cabeca_y + 8, 6, 4))
    elif pose == "aviso":
        # Olhos arregalados e sobrancelhas tensas
        pygame.draw.rect(surf, BRANCO, (cx - 6, cabeca_y + 2, 4, 4))
        pygame.draw.rect(surf, BRANCO, (cx + 2, cabeca_y + 2, 4, 4))
        surf.set_at((cx - 4, cabeca_y + 4), PRETO)
        surf.set_at((cx + 4, cabeca_y + 4), PRETO)
        # Sobrancelhas franzidas
        pygame.draw.line(surf, PRETO, (cx - 6, cabeca_y + 1), (cx - 2, cabeca_y + 3), 1)
        pygame.draw.line(surf, PRETO, (cx + 6, cabeca_y + 1), (cx + 2, cabeca_y + 3), 1)
        # Boca fechada determinada
        pygame.draw.line(surf, PRETO, (cx - 3, cabeca_y + 9), (cx + 3, cabeca_y + 9), 1)
    elif pose == "golpe":
        # Expressão de fúria e esforço
        pygame.draw.line(surf, PRETO, (cx - 6, cabeca_y + 3), (cx - 2, cabeca_y + 5), 2)
        pygame.draw.line(surf, PRETO, (cx + 6, cabeca_y + 3), (cx + 2, cabeca_y + 5), 2)
        # Boca aberta gritando
        pygame.draw.rect(surf, (140, 20, 20), (cx - 4, cabeca_y + 8, 8, 4), border_radius=2)
    else:  # espera
        # Olhos vivos e sorriso/expressão cômica
        pygame.draw.rect(surf, BRANCO, (cx - 5, cabeca_y + 3, 3, 3))
        pygame.draw.rect(surf, BRANCO, (cx + 2, cabeca_y + 3, 3, 3))
        surf.set_at((cx - 4, cabeca_y + 4), PRETO)
        surf.set_at((cx + 3, cabeca_y + 4), PRETO)
        if estilo in ("porchat", "tirulipa"):
            # Sorriso largo e expressivo
            pygame.draw.arc(surf, PRETO, (cx - 5, cabeca_y + 6, 10, 5), 3.14, 6.28, 1)
        else:
            # Sorriso de canto ou confiante
            pygame.draw.line(surf, PRETO, (cx - 3, cabeca_y + 8), (cx + 3, cabeca_y + 8), 1)

    # 5. BRAÇOS E LUVAS DE BOXE
    if pose == "espera":
        # Guarda clássica erguida na frente do peito
        pygame.draw.rect(surf, tom_pele, (cx - 15, corpo_y + 3, 5, 12), border_radius=2)
        pygame.draw.rect(surf, tom_pele, (cx + 10, corpo_y + 3, 5, 12), border_radius=2)
        # Luvas protegendo o queixo
        pygame.draw.ellipse(surf, cor_luvas, (cx - 14, corpo_y + 1, 9, 10))
        pygame.draw.ellipse(surf, cor_luvas, (cx + 5, corpo_y + 1, 9, 10))
    elif pose == "aviso":
        # Um punho recuado preparando impulso e o outro em guarda
        pygame.draw.rect(surf, tom_pele, (cx - 16, corpo_y + 4, 5, 10))
        pygame.draw.rect(surf, tom_pele, (cx + 11, corpo_y + 1, 5, 10))
        pygame.draw.ellipse(surf, cor_luvas, (cx - 16, corpo_y + 6, 10, 10))
        pygame.draw.ellipse(surf, (255, 100, 100), (cx + 8, corpo_y - 3, 11, 11))  # Luva armada
    elif pose == "golpe":
        # Soco direto em direção à tela com luva ampliada
        pygame.draw.rect(surf, tom_pele, (cx - 13, corpo_y + 5, 5, 10))
        pygame.draw.ellipse(surf, cor_luvas, (cx - 14, corpo_y + 8, 9, 9))
        # Braço estendido com golpe gigante
        pygame.draw.rect(surf, tom_pele, (cx + 2, corpo_y + 2, 8, 12))
        pygame.draw.circle(surf, cor_luvas, (cx + 8, corpo_y + 14), 9)
        pygame.draw.circle(surf, BRANCO, (cx + 6, corpo_y + 12), 2)  # Brilho
    elif pose == "defesa":
        # Guarda fechada com duas luvas cobrindo o queixo/peito
        pygame.draw.rect(surf, tom_pele, (cx - 10, corpo_y + 2, 5, 12), border_radius=2)
        pygame.draw.rect(surf, tom_pele, (cx + 5, corpo_y + 2, 5, 12), border_radius=2)
        pygame.draw.ellipse(surf, cor_luvas, (cx - 9, corpo_y - 1, 9, 11))
        pygame.draw.ellipse(surf, cor_luvas, (cx, corpo_y - 1, 9, 11))
    elif pose in ("intro", "taunt"):
        # Pose de provocação com luva apontada para a frente (gentili_b06_taunt)
        pygame.draw.rect(surf, tom_pele, (cx - 15, corpo_y + 6, 5, 10))
        pygame.draw.ellipse(surf, cor_luvas, (cx - 16, corpo_y + 8, 9, 9))
        pygame.draw.rect(surf, tom_pele, (cx + 6, corpo_y + 4, 10, 5))
        pygame.draw.ellipse(surf, cor_luvas, (cx + 14, corpo_y + 2, 10, 9))
        pygame.draw.rect(surf, (255, 160, 40), (cx + 22, corpo_y + 4, 4, 3))
    elif pose == "recuperacao":
        # Guarda completamente baixa e aberta, vulnerável a contra-ataques
        pygame.draw.rect(surf, tom_pele, (cx - 17, corpo_y + 6, 5, 14), border_radius=2)
        pygame.draw.rect(surf, tom_pele, (cx + 12, corpo_y + 6, 5, 14), border_radius=2)
        pygame.draw.ellipse(surf, cor_luvas, (cx - 18, corpo_y + 16, 9, 9))
        pygame.draw.ellipse(surf, cor_luvas, (cx + 9, corpo_y + 16, 9, 9))

    return surf


def obter_sprite_lutador(nome, pose="espera"):
    """Retorna o sprite cacheado do lutador ampliado em pixel art."""
    chave = (nome, pose)
    if chave not in _CACHE_SPRITES_LUTADORES:
        # Se for taunt e existir arquivo em assets/sprites/<lutador>/<lutador>_taunt.png, use-o
        surf_custom = None
        if pose in ("taunt", "intro"):
            nome_slug = nome.lower().replace(" ", "_")
            caminhos = [
                os.path.join("assets", "sprites", nome_slug, f"{nome_slug}_taunt.png"),
                os.path.join("assets", "sprites", nome, f"{nome}_taunt.png"),
            ]
            for c in caminhos:
                if os.path.exists(c):
                    try:
                        carregada = pygame.image.load(c).convert_alpha()
                        surf_custom = pygame.transform.scale(carregada, (216, 288))
                        break
                    except Exception:
                        pass

        if surf_custom:
            surf_ampliada = surf_custom
        else:
            surf_pixel = desenhar_lutador_base(nome, pose)
            # Escala 4.5x: 48x64 -> 216x288
            surf_ampliada = ampliar_pixel_art(surf_pixel, 4.5)

        surf_flash = criar_sprite_silhueta_branca(surf_ampliada)
        _CACHE_SPRITES_LUTADORES[chave] = {
            "normal": surf_ampliada,
            "flash": surf_flash
        }
    return _CACHE_SPRITES_LUTADORES[chave]


# -------------------------------------------------------------
# Gerador de Sprites do Jogador (Visto de Costas)
# -------------------------------------------------------------
def desenhar_jogador_base(pose="espera"):
    """
    Desenha o jogador visto de costas estilo arcade (36x48).
    """
    surf = criar_superficie_pixel(36, 48)
    cx = 18

    # Cores do jogador
    tom_pele = (230, 180, 140)
    tom_pele_sombra = (200, 150, 110)
    cor_cabelo = (40, 30, 25)
    cor_calcao = (50, 100, 210)  # Azul com listra branca
    cor_luvas = (220, 40, 40)    # Luvas vermelhas

    cabeca_y = 6
    corpo_y = 15

    if pose == "soco":
        corpo_y = 13
        cabeca_y = 4
    elif pose == "dano":
        corpo_y = 17
        cabeca_y = 8
    elif pose == "abaixado":
        corpo_y = 22
        cabeca_y = 14
    elif pose == "pulando":
        corpo_y = 9
        cabeca_y = 1

    # Cabeça (de costas)
    pygame.draw.ellipse(surf, tom_pele, (cx - 6, cabeca_y, 12, 11))
    # Cabelo cobrindo a nuca e topo da cabeça
    pygame.draw.ellipse(surf, cor_cabelo, (cx - 7, cabeca_y - 2, 14, 9))
    pygame.draw.rect(surf, cor_cabelo, (cx - 6, cabeca_y + 3, 12, 4))

    # Tronco (costas musculosas com sombreamento sutil)
    pygame.draw.rect(surf, tom_pele, (cx - 9, corpo_y, 18, 16), border_radius=3)
    # Linha da espinha e escápulas
    pygame.draw.line(surf, tom_pele_sombra, (cx, corpo_y + 1), (cx, corpo_y + 14), 1)
    pygame.draw.line(surf, tom_pele_sombra, (cx - 6, corpo_y + 4), (cx - 2, corpo_y + 8), 1)
    pygame.draw.line(surf, tom_pele_sombra, (cx + 6, corpo_y + 4), (cx + 2, corpo_y + 8), 1)

    # Calção de boxe
    pygame.draw.rect(surf, cor_calcao, (cx - 10, corpo_y + 14, 20, 14), border_radius=2)
    pygame.draw.rect(surf, BRANCO, (cx - 10, corpo_y + 13, 20, 2))  # Elástico branco
    pygame.draw.line(surf, BRANCO, (cx, corpo_y + 14), (cx, corpo_y + 26), 1)

    # Braços e luvas erguidas
    if pose == "soco":
        # Braço esquerdo armado e braço direito esticado socando para a frente
        pygame.draw.rect(surf, tom_pele, (cx - 13, corpo_y + 2, 5, 8))
        pygame.draw.ellipse(surf, cor_luvas, (cx - 14, corpo_y, 7, 7))

        pygame.draw.rect(surf, tom_pele, (cx + 2, corpo_y - 4, 6, 12))
        pygame.draw.circle(surf, cor_luvas, (cx + 5, corpo_y - 7), 6)  # Soco estendido no topo
    elif pose == "dano":
        # Braços sacudidos com o impacto
        pygame.draw.rect(surf, tom_pele, (cx - 15, corpo_y + 4, 5, 8))
        pygame.draw.rect(surf, tom_pele, (cx + 10, corpo_y + 4, 5, 8))
        pygame.draw.ellipse(surf, cor_luvas, (cx - 16, corpo_y + 10, 7, 7))
        pygame.draw.ellipse(surf, cor_luvas, (cx + 9, corpo_y + 10, 7, 7))
    else:  # espera, esquiva ou abaixado
        # Guarda alta clássica
        pygame.draw.rect(surf, tom_pele, (cx - 13, corpo_y + 1, 5, 10))
        pygame.draw.rect(surf, tom_pele, (cx + 8, corpo_y + 1, 5, 10))
        pygame.draw.ellipse(surf, cor_luvas, (cx - 14, corpo_y - 2, 8, 8))
        pygame.draw.ellipse(surf, cor_luvas, (cx + 6, corpo_y - 2, 8, 8))

    return surf


def obter_sprite_jogador(pose="espera"):
    """Retorna o sprite cacheado do jogador ampliado em pixel art."""
    if pose not in _CACHE_SPRITES_JOGADOR:
        surf_pixel = desenhar_jogador_base(pose)
        # Escala 4x: 36x48 -> 144x192
        surf_ampliada = ampliar_pixel_art(surf_pixel, 4.0)
        surf_flash = criar_sprite_silhueta_branca(surf_ampliada)
        _CACHE_SPRITES_JOGADOR[pose] = {
            "normal": surf_ampliada,
            "flash": surf_flash
        }
    return _CACHE_SPRITES_JOGADOR[pose]


# -------------------------------------------------------------
# Elementos de Interface e Cenário (Ringue de Boxe)
# -------------------------------------------------------------
def desenhar_cenario_ringue(tela):
    """Renderiza a plateia e o ringue com iluminação e cordas (suporte a assets/Arena/fundo_1.png)."""
    caminho_fundo = os.path.join("assets", "Arena", "fundo_1.png")
    if os.path.exists(caminho_fundo):
        try:
            if "_FUNDO_ARENA_SURF" not in globals():
                global _FUNDO_ARENA_SURF
                _fundo_carregado = pygame.image.load(caminho_fundo)
                if pygame.display.get_surface() is not None:
                    _fundo_carregado = _fundo_carregado.convert()
                _FUNDO_ARENA_SURF = pygame.transform.scale(_fundo_carregado, (LARGURA, ALTURA))
            tela.blit(_FUNDO_ARENA_SURF, (0, 0))
            return
        except Exception:
            pass

    # Fundo escuro da arena com gradiente sutil (fallback)
    tela.fill(COR_FUNDO)

    # Plateia sombreada ao fundo (silhuetas de espectadores)
    for i in range(0, LARGURA, 32):
        alt = 130 + (i % 3) * 6
        pygame.draw.circle(tela, (35, 35, 55), (i + 16, alt), 12)
        pygame.draw.rect(tela, (30, 30, 48), (i + 4, alt + 8, 24, 25))

    # Luzes dos refletores superiores
    pygame.draw.polygon(tela, (45, 45, 75), [(0, 0), (220, 0), (120, 180)])
    pygame.draw.polygon(tela, (45, 45, 75), [(LARGURA, 0), (LARGURA - 220, 0), (LARGURA - 120, 180)])

    # Cordas do ringue
    y_cordas = [180, 220, 260]
    cores_cordas = [(220, 50, 50), (240, 240, 240), (50, 90, 220)]
    for y, cor in zip(y_cordas, cores_cordas):
        pygame.draw.line(tela, cor, (20, y), (LARGURA - 20, y), 5)

    # Postes dos cantos do ringue
    pygame.draw.rect(tela, (180, 180, 190), (15, 150, 20, 300), border_radius=4)
    pygame.draw.rect(tela, (180, 180, 190), (LARGURA - 35, 150, 20, 300), border_radius=4)
    pygame.draw.rect(tela, (50, 50, 80), (20, 150, 10, 300))
    pygame.draw.rect(tela, (50, 50, 80), (LARGURA - 30, 150, 10, 300))

    # Piso / Lona do ringue em perspectiva
    pygame.draw.polygon(tela, (45, 48, 65), [
        (20, 280), (LARGURA - 20, 280),
        (LARGURA + 60, ALTURA), (-60, ALTURA)
    ])
    # Linha de divisão da lona
    pygame.draw.line(tela, (60, 65, 85), (LARGURA // 2, 280), (LARGURA // 2, ALTURA), 2)


def barra(tela, x, y, largura, atual, maximo, cor):
    """Desenha uma barra de vida estilizada estilo arcade com efeito chanfrado."""
    # Sombra e fundo da barra
    pygame.draw.rect(tela, (20, 20, 25), (x - 2, y - 2, largura + 4, 24), border_radius=4)
    pygame.draw.rect(tela, (55, 55, 65), (x, y, largura, 20), border_radius=3)

    preenchido = int(largura * max(0, atual) / max(1, maximo))
    if preenchido > 0:
        pygame.draw.rect(tela, cor, (x, y, preenchido, 20), border_radius=3)
        # Brilho superior na barra
        pygame.draw.line(tela, BRANCO, (x + 2, y + 2), (x + preenchido - 2, y + 2), 2)

    # Borda externa metálica
    pygame.draw.rect(tela, (220, 220, 230), (x - 1, y - 1, largura + 2, 22), 2, border_radius=3)


def texto(tela, fonte, msg, centro, cor=BRANCO, sombra=True):
    """Renderiza um texto com efeito de sombra para leitura impecável em jogo de luta."""
    if sombra:
        img_sombra = fonte.render(msg, True, (15, 15, 20))
        cx, cy = centro
        tela.blit(img_sombra, img_sombra.get_rect(center=(cx + 2, cy + 2)))

    img = fonte.render(msg, True, cor)
    tela.blit(img, img.get_rect(center=centro))


def desenhar_luta(tela, fontes, jogador, inimigo, tempo_jogo=0.0):
    """
    Renderiza toda a cena de combate:
    - Cenário do ringue
    - Oponente com pose, respiração, tremor de aviso, estrelas de tontura e flash de dano
    - Jogador visto de costas com esquivas, soco e flash de dano
    - HUD informativo com barras de vida, nomes e instruções
    """
    desenhar_cenario_ringue(tela)
    cx = LARGURA // 2

    # 1. RENDERIZAÇÃO DO INIMIGO
    # Verifica se o inimigo possui frame de animação real carregado
    frame_real_ini = None
    if hasattr(inimigo, "obter_frame_atual"):
        frame_real_ini = inimigo.obter_frame_atual()

    # Identifica a pose atual do inimigo (fallback)
    pose_inimigo = inimigo.estado
    if inimigo.vida <= 0:
        pose_inimigo = "queda"
    elif inimigo.estado == "recuperacao" and not getattr(inimigo, "atordoado", False):
        pose_inimigo = "espera"
    elif inimigo.estado not in ("espera", "aviso", "ataque", "recuperacao"):
        pose_inimigo = "espera"
    elif inimigo.estado == "ataque":
        pose_inimigo = "golpe"

    sprites_ini = obter_sprite_lutador(inimigo.dados["nome"], pose_inimigo)

    # Efeito de respiração sutil na espera (senoide no tempo)
    offset_respira = 0
    if pose_inimigo == "espera":
        offset_respira = int(math.sin(tempo_jogo * 5.0) * 3.5)

    # Efeito de tremor no aviso
    tremor_x, tremor_y = 0, 0
    if inimigo.estado == "aviso":
        tremor_x = random.randint(-4, 4)
        tremor_y = random.randint(-3, 3)

    # Posição central do adversário
    pos_x = cx + tremor_x
    pos_y = 175 + offset_respira + tremor_y

    # Efeito visual de Aura Flamejante para a Fase 2 (Rei Whind no Modo Fúria)
    if getattr(inimigo, "fase2_ativada", False):
        raio_aura = int(95 + 8 * math.sin(tempo_jogo * 15.0))
        surf_aura = pygame.Surface((raio_aura * 2, raio_aura * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf_aura, (255, 120, 20, 45), (raio_aura, raio_aura), raio_aura)
        pygame.draw.circle(surf_aura, (255, 220, 50, 70), (raio_aura, raio_aura), int(raio_aura * 0.75))
        tela.blit(surf_aura, surf_aura.get_rect(center=(pos_x, pos_y + 110)))

    # Escolhe a textura (frame real de animação ou sprite gerado por código)
    if frame_real_ini is not None:
        rect_ini = frame_real_ini.get_rect(center=(pos_x, pos_y + 110))
        tela.blit(frame_real_ini, rect_ini)
    else:
        img_ini = sprites_ini["flash"] if getattr(inimigo, "timer_flash", 0) > 0 else sprites_ini["normal"]
        rect_ini = img_ini.get_rect(center=(pos_x, pos_y + 110))
        tela.blit(img_ini, rect_ini)

    # Efeito visual de estrelas de tontura quando vulnerável em recuperação
    if getattr(inimigo, "atordoado", False):
        num_estrelas = 5 if getattr(inimigo, "acertou_fraqueza", False) else 3
        raio_orbita = 50 if getattr(inimigo, "acertou_fraqueza", False) else 40
        for i in range(num_estrelas):
            angulo = tempo_jogo * 7.0 + i * (2 * math.pi / num_estrelas)
            star_x = pos_x + math.cos(angulo) * raio_orbita
            star_y = (pos_y + 10) + math.sin(angulo) * 16
            pygame.draw.circle(tela, AMARELO_DESTAQUE, (int(star_x), int(star_y)), 7)
            pygame.draw.circle(tela, BRANCO, (int(star_x), int(star_y)), 3)

        if getattr(inimigo, "acertou_fraqueza", False):
            texto(tela, fontes["pequena"], "★ FRAQUEZA EXPLORADA! ★", (cx, pos_y - 25), AMARELO_VULNERAVEL)

    # Banner de anúncio da Fase 2 do Rei Whind
    if getattr(inimigo, "timer_aviso_fase2", 0) > 0:
        escala_alerta = 1.0 + 0.1 * math.sin(tempo_jogo * 25.0)
        fonte_alerta = pygame.font.Font(None, int(36 * escala_alerta))
        pygame.draw.rect(tela, (180, 40, 20), (cx - 260, 100, 520, 42), border_radius=6)
        pygame.draw.rect(tela, (255, 215, 0), (cx - 260, 100, 520, 42), 2, border_radius=6)
        texto(tela, fonte_alerta, "SEGUNDA FASE! O REI WHIND AUMENTOU A PRESSÃO!", (cx, 121), BRANCO)

    # Indicador de aviso de golpe com suporte aos variados tipos de ataque
    if inimigo.estado == "aviso":
        escala_pulso = 1.0 + 0.18 * math.sin(tempo_jogo * 20.0)
        tamanho_aviso = int(72 * escala_pulso)
        fonte_aviso = pygame.font.Font(None, tamanho_aviso)
        fonte_dica = fontes["pequena"]

        tipo = getattr(inimigo, "tipo_aviso", "gancho_esquerdo")
        if tipo == "gancho_esquerdo":
            pos_aviso = (cx - 150, 210)
            texto(tela, fonte_aviso, "◄", pos_aviso, VERMELHO_VIDA)
            texto(tela, fonte_dica, "DESVIE DIREITA! (D)", (cx - 150, 260), AMARELO_DESTAQUE)
        elif tipo == "gancho_direito":
            pos_aviso = (cx + 150, 210)
            texto(tela, fonte_aviso, "►", pos_aviso, VERMELHO_VIDA)
            texto(tela, fonte_dica, "DESVIE ESQUERDA! (A)", (cx + 150, 260), AMARELO_DESTAQUE)
        elif tipo == "soco_alto":
            pos_aviso = (cx, 130)
            texto(tela, fonte_aviso, "▼", pos_aviso, (255, 60, 60))
            texto(tela, fonte_dica, "ABAIXE! (S / Seta Baixo)", (cx, 175), AMARELO_DESTAQUE)
        elif tipo == "soco_baixo":
            pos_aviso = (cx, 320)
            texto(tela, fonte_aviso, "▲", pos_aviso, (255, 180, 40))
            texto(tela, fonte_dica, "PULE! (W / Seta Cima)", (cx, 360), AMARELO_DESTAQUE)

    # 2. RENDERIZAÇÃO DO JOGADOR (VISTO DE COSTAS)
    frame_real_jog = None
    if hasattr(jogador, "obter_frame_atual"):
        frame_real_jog = jogador.obter_frame_atual()

    # Define pose do jogador (fallback procedural)
    if getattr(jogador, "timer_flash", 0) > 0:
        pose_jogador = "dano"
    elif jogador.soco_timer > 0:
        pose_jogador = "soco"
    elif getattr(jogador, "pulando", False):
        pose_jogador = "pulando"
    elif getattr(jogador, "abaixado", False):
        pose_jogador = "abaixado"
    else:
        pose_jogador = "espera"

    # Offset lateral por posição (-1 esquerda, 0 centro, 1 direita)
    jx = cx + jogador.posicao * 130
    jy = 490

    # Ajustes verticais para pulo e abaixar
    if pose_jogador == "pulando":
        jy = 430
    elif pose_jogador == "abaixado":
        jy = 530

    if frame_real_jog is not None:
        rect_jog = frame_real_jog.get_rect(center=(jx, jy))
        tela.blit(frame_real_jog, rect_jog)
    else:
        sprites_jog = obter_sprite_jogador(pose_jogador)
        img_jog = sprites_jog["flash"] if getattr(jogador, "timer_flash", 0) > 0 else sprites_jog["normal"]
        rect_jog = img_jog.get_rect(center=(jx, jy))
        tela.blit(img_jog, rect_jog)

    # 3. HUD (INTERFACE SUPERIOR E INFERIOR)
    # Vida do Inimigo
    texto(tela, fontes["media"], inimigo.dados["nome"].upper(), (cx, 25), AMARELO_DESTAQUE)
    barra(tela, 180, 45, 440, inimigo.vida, inimigo.vida_max, VERMELHO_VIDA)
    # Vida numérica do inimigo
    texto(tela, fontes["pequena"], f"{max(0, int(inimigo.vida))} / {inimigo.vida_max}", (cx, 55), BRANCO)

    # Vida do Jogador
    texto(tela, fontes["pequena"], "VOCÊ", (80, 535), BRANCO)
    barra(tela, 25, 555, 220, jogador.vida, 100, VERDE_VIDA)
    texto(tela, fontes["pequena"], f"{max(0, int(jogador.vida))} / 100", (135, 565), BRANCO)

    # Legenda de controles
    texto(tela, fontes["pequena"], "A/D: Desviar | W: Pular | S: Abaixar | ESPAÇO: Socar | P: Pausar | M: Mudo",
          (cx, 585), CINZA_CLARO)
