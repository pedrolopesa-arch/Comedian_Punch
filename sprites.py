import pygame
from config import LARGURA, ALTURA, COR_FUNDO

# Funções de renderização de sprites e interface visual

def barra(tela, x, y, largura, atual, maximo, cor):
    """Desenha uma barra de progresso (vida)."""
    pygame.draw.rect(tela, (50, 50, 50), (x, y, largura, 20))
    preenchido = int(largura * max(0, atual) / max(1, maximo))
    pygame.draw.rect(tela, cor, (x, y, preenchido, 20))
    pygame.draw.rect(tela, (255, 255, 255), (x, y, largura, 20), 2)


def texto(tela, fonte, msg, centro, cor=(255, 255, 255)):
    """Renderiza um texto centralizado na tela."""
    img = fonte.render(msg, True, cor)
    tela.blit(img, img.get_rect(center=centro))


def desenhar_luta(tela, fontes, jogador, inimigo):
    """Desenha a arena de luta, o oponente, o jogador e a interface de status."""
    tela.fill(COR_FUNDO)
    cor = inimigo.dados["cor"]
    cx = LARGURA // 2

    # Lutador (representação geométrica base)
    corpo = pygame.Rect(0, 0, 160, 260)
    corpo.center = (cx, 280)
    pygame.draw.rect(tela, cor, corpo, border_radius=20)
    pygame.draw.circle(tela, cor, (cx, 130), 55)
    if inimigo.estado == "recuperacao":
        pygame.draw.circle(tela, (255, 255, 120), (cx, 130), 55, 4)  # vulnerável

    # Braço do golpe
    if inimigo.estado in ("aviso", "ataque"):
        raio = 25 if inimigo.estado == "aviso" else 45
        pygame.draw.circle(tela, (255, 80, 80), (cx + inimigo.lado * 130, 300), raio)
    if inimigo.estado == "aviso":
        texto(tela, fontes["grande"], "!", (cx + inimigo.lado * 130, 230), (255, 220, 0))

    # Jogador (visto de costas, parte de baixo da tela)
    jx = cx + jogador.posicao * 120
    pygame.draw.rect(tela, (230, 230, 230), (jx - 40, 470, 80, 130), border_radius=12)
    if jogador.soco_timer > 0:
        pygame.draw.circle(tela, (255, 255, 255), (jx, 400), 30)

    # HUD
    texto(tela, fontes["media"], inimigo.dados["nome"], (cx, 25))
    barra(tela, 200, 45, 400, inimigo.vida, inimigo.vida_max, (220, 60, 60))
    texto(tela, fontes["pequena"], "Você", (70, 540))
    barra(tela, 20, 560, 200, jogador.vida, 100, (60, 200, 90))
    texto(tela, fontes["pequena"], "Setas/A-D: desviar   Espaço/J: socar quando ele estiver vulnerável",
          (cx, 585), (170, 170, 170))
