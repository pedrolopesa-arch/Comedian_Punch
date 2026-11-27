import sys
import math
import pygame

from config import (
    LARGURA, ALTURA, FPS, COR_INTRO, COR_DERROTA, COR_VITORIA,
    AMARELO_DESTAQUE, BRANCO, CINZA_CLARO, CINZA_ESCURO, PRETO, VERDE_VIDA, VERMELHO_VIDA,
    TITULO, CREDITOS
)
from jogador import Jogador
from inimigo import Inimigo
from lutadores import LUTADORES
from sprites import desenhar_luta, texto, obter_sprite_lutador, obter_sprite_jogador, desenhar_cenario_ringue
from audio import audio
from telas import Botao, Taunt, TelaApresentacao, tela_controles, desenhar_luva_cursor, carregar_logo


def desenhar_balao_fala(tela, fontes, fala, autor, pos_y=380):
    """Renderiza um balão estilizado com a fala cômica do lutador."""
    cx = LARGURA // 2
    largura_caixa = 700
    altura_caixa = 85
    rect_caixa = pygame.Rect(cx - largura_caixa // 2, pos_y, largura_caixa, altura_caixa)

    pygame.draw.rect(tela, (30, 30, 48), rect_caixa, border_radius=10)
    pygame.draw.rect(tela, AMARELO_DESTAQUE, rect_caixa, 2, border_radius=10)

    texto(tela, fontes["pequena"], f"{autor}:", (cx, pos_y + 22), AMARELO_DESTAQUE)
    texto(tela, fontes["pequena"], f'"{fala}"', (cx, pos_y + 54), BRANCO)


def desenhar_hud_audio(tela, fontes):
    """Exibe o status do som e volume no canto superior direito."""
    status_som = "MUDO (M)" if audio.mutado else f"SOM: {int(audio.volume * 100)}% (+/- | M)"
    cor = (255, 100, 100) if audio.mutado else (180, 220, 255)
    texto(tela, fontes["pequena"], status_som, (LARGURA - 110, 18), cor)


def desenhar_tela_pausa(tela, fontes, botao_continuar, botao_sair):
    """Renderiza a sobreposição estilizada de pausa usando a classe Botao."""
    cx = LARGURA // 2
    cy = ALTURA // 2

    overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
    overlay.fill((10, 10, 20, 195))
    tela.blit(overlay, (0, 0))

    painel = pygame.Rect(cx - 240, cy - 165, 480, 330)
    pygame.draw.rect(tela, (25, 25, 40), painel, border_radius=12)
    pygame.draw.rect(tela, AMARELO_DESTAQUE, painel, 3, border_radius=12)

    texto(tela, fontes["grande"], "PAUSA", (cx, cy - 100), AMARELO_DESTAQUE)
    texto(tela, fontes["media"], "LUTA SUSPENSA", (cx, cy - 45), BRANCO)

    botao_continuar.desenhar(tela)
    botao_sair.desenhar(tela)

    texto(tela, fontes["pequena"], "[M] Ligar / Desligar Som (Mudo)", (cx, cy + 95), CINZA_CLARO)
    texto(tela, fontes["pequena"], "[+/-] Ajustar Volume do Áudio", (cx, cy + 120), CINZA_CLARO)


def main():
    pygame.init()
    modo_tela_cheia = False
    tela = pygame.display.set_mode((LARGURA, ALTURA), pygame.RESIZABLE | pygame.SCALED)
    pygame.display.set_caption(TITULO)
    relogio = pygame.time.Clock()
    fontes = {
        "titulo": pygame.font.Font(None, 62),
        "grande": pygame.font.Font(None, 78),
        "media": pygame.font.Font(None, 36),
        "pequena": pygame.font.Font(None, 24),
    }

    # Máquina de estados: "menu", "controles", "apresentacao", "intro", "taunt", "luta", "vitoria_round", "derrota", "fim"
    estado = "menu"
    opcao_menu = 0
    opcoes_menu = ["START", "CONTROLES", "SAIR"]

    cx = LARGURA // 2

    # Botões do Menu Inicial
    botoes_menu = [
        Botao("START", fontes["media"], pygame.Rect(cx - 130, 395, 260, 44)),
        Botao("CONTROLES", fontes["media"], pygame.Rect(cx - 130, 448, 260, 44)),
        Botao("SAIR", fontes["media"], pygame.Rect(cx - 130, 501, 260, 44)),
    ]

    # Botão Voltar da tela de controles
    botao_voltar_controles = Botao("VOLTAR", fontes["media"], pygame.Rect(cx - 100, 485, 200, 40))

    # Botões da tela de pausa
    botao_continuar_pausa = Botao("CONTINUAR (P)", fontes["pequena"], pygame.Rect(cx - 130, ALTURA // 2 + 10, 260, 35))
    botao_sair_pausa = Botao("SAIR PARA O MENU (ESC)", fontes["pequena"], pygame.Rect(cx - 130, ALTURA // 2 + 55, 260, 35))

    indice = 0
    jogador = Jogador()
    inimigo = Inimigo(LUTADORES[indice])
    apresentacao_atual = None
    taunt_atual = None
    pausado = False
    confirmando_sair = False
    timer_intro = 2.8
    timer_vitoria = 3.0
    timer_nocaute = 0.0
    tempo_jogo = 0.0
    tempo_proxima_esquiva = 0.0

    while True:
        dt = relogio.tick(FPS) / 1000.0
        tempo_jogo += dt
        cx = LARGURA // 2

        # ---------------------------------------------------------
        # PROCESSAMENTO DE EVENTOS
        # ---------------------------------------------------------
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if evento.type == pygame.VIDEORESIZE:
                if not modo_tela_cheia:
                    tela = pygame.display.set_mode((evento.w, evento.h), pygame.RESIZABLE | pygame.SCALED)

            if evento.type == pygame.KEYDOWN:
                # F11: Alternar Tela Cheia
                if evento.key == pygame.K_F11:
                    modo_tela_cheia = not modo_tela_cheia
                    flags = pygame.FULLSCREEN | pygame.SCALED if modo_tela_cheia else pygame.RESIZABLE | pygame.SCALED
                    tela = pygame.display.set_mode((LARGURA, ALTURA), flags)

                # Controles globais de áudio
                if evento.key == pygame.K_m:
                    audio.alternar_mudo()
                elif evento.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
                    audio.ajustar_volume(0.1)
                elif evento.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    audio.ajustar_volume(-0.1)

                # Controle de Pausa durante a luta ou taunt
                if evento.key == pygame.K_p and estado in ("luta", "taunt"):
                    pausado = not pausado
                    if pausado:
                        audio.parar_musica()
                    else:
                        if estado == "luta":
                            tipo_mus = "chefe" if "Whind" in inimigo.dados["nome"] else "normal"
                            audio.tocar_musica(tipo_mus)
                    continue

                # Se estiver pausado, processa apenas os comandos da tela de pausa
                if pausado:
                    if evento.key == pygame.K_ESCAPE:
                        pausado = False
                        estado = "menu"
                        audio.parar_musica()
                    continue

                # Confirmação de SAIR na tela de abertura
                if estado == "menu" and confirmando_sair:
                    if evento.key in (pygame.K_s, pygame.K_y):
                        pygame.quit()
                        sys.exit()
                    elif evento.key in (pygame.K_n, pygame.K_ESCAPE):
                        confirmando_sair = False
                    continue

                # Eventos do Menu Inicial
                if estado == "menu":
                    if evento.key == pygame.K_ESCAPE:
                        confirmando_sair = True
                    elif evento.key in (pygame.K_UP, pygame.K_w):
                        opcao_menu = (opcao_menu - 1) % len(opcoes_menu)
                        audio.tocar_som("soco_ar", 0.16)
                    elif evento.key in (pygame.K_DOWN, pygame.K_s):
                        opcao_menu = (opcao_menu + 1) % len(opcoes_menu)
                        audio.tocar_som("soco_ar", 0.16)
                    elif evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                        audio.tocar_som("soco_acerto")
                        if opcao_menu == 0:  # START
                            indice = 0
                            jogador = Jogador()
                            inimigo = Inimigo(LUTADORES[indice])
                            estado = "apresentacao"
                            apresentacao_atual = TelaApresentacao(inimigo, indice + 1, len(LUTADORES))
                        elif opcao_menu == 1:  # CONTROLES
                            estado = "controles"
                        elif opcao_menu == 2:  # SAIR
                            confirmando_sair = True

                # Eventos da Tela de Apresentação
                elif estado == "apresentacao":
                    if evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                        if apresentacao_atual:
                            apresentacao_atual.pular()

                # Eventos da Tela de Controles
                elif estado == "controles":
                    if evento.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                        audio.tocar_som("soco_ar")
                        estado = "menu"

                # Eventos do Taunt (Sequência de provocação)
                elif estado == "taunt":
                    if evento.key in (pygame.K_SPACE, pygame.K_j):
                        if taunt_atual:
                            taunt_atual.responder()
                    elif evento.key == pygame.K_RETURN:
                        if taunt_atual:
                            taunt_atual.pular()

                # Eventos durante o Combate
                elif estado == "luta" and not pausado:
                    if evento.key in (pygame.K_SPACE, pygame.K_j):
                        jogador.socar(inimigo)
                    elif evento.key in (pygame.K_w, pygame.K_UP):
                        jogador.pular()
                    elif evento.key in (pygame.K_s, pygame.K_DOWN):
                        jogador.abaixar()

                # Avançar apresentação Versus rapidamente
                elif estado == "intro" and evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                    timer_intro = 0.0

                # Avançar tela de vitória do round
                elif estado == "vitoria_round" and evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                    timer_vitoria = 0.0

                # Telas de Derrota ou Vitória Final: R recomeça, ESC volta ao menu
                elif estado in ("derrota", "fim"):
                    if evento.key == pygame.K_r:
                        indice = 0
                        jogador = Jogador()
                        inimigo = Inimigo(LUTADORES[indice])
                        estado = "apresentacao"
                        apresentacao_atual = TelaApresentacao(inimigo, indice + 1, len(LUTADORES))
                        audio.parar_musica()
                    elif evento.key == pygame.K_ESCAPE:
                        estado = "menu"
                        audio.parar_musica()

            # Suporte a mouse no Menu Inicial
            if estado == "menu" and not confirmando_sair:
                if evento.type == pygame.MOUSEMOTION:
                    for i, b in enumerate(botoes_menu):
                        if b.rect.collidepoint(evento.pos):
                            if opcao_menu != i:
                                opcao_menu = i
                                audio.tocar_som("soco_ar", 0.16)
                elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                    for i, b in enumerate(botoes_menu):
                        if b.rect.collidepoint(evento.pos):
                            audio.tocar_som("soco_acerto")
                            if i == 0:
                                indice = 0
                                jogador = Jogador()
                                inimigo = Inimigo(LUTADORES[indice])
                                estado = "apresentacao"
                                apresentacao_atual = TelaApresentacao(inimigo, indice + 1, len(LUTADORES))
                            elif i == 1:
                                estado = "controles"
                            elif i == 2:
                                confirmando_sair = True

            # Mouse na tela de Controles
            elif estado == "controles":
                if botao_voltar_controles.tratar_evento(evento):
                    audio.tocar_som("soco_ar")
                    estado = "menu"

            # Mouse na tela de Pausa
            if pausado:
                if botao_continuar_pausa.tratar_evento(evento):
                    pausado = False
                    tipo_mus = "chefe" if "Whind" in inimigo.dados["nome"] else "normal"
                    audio.tocar_musica(tipo_mus)
                elif botao_sair_pausa.tratar_evento(evento):
                    pausado = False
                    estado = "menu"
                    audio.parar_musica()

        # ---------------------------------------------------------
        # ATUALIZAÇÃO E RENDERIZAÇÃO POR ESTADO
        # ---------------------------------------------------------
        if pausado:
            # Mantém a cena do combate congelada sob a tela de pausa
            desenhar_luta(tela, fontes, jogador, inimigo, tempo_jogo)
            desenhar_tela_pausa(tela, fontes, botao_continuar_pausa, botao_sair_pausa)
            desenhar_hud_audio(tela, fontes)
            pygame.display.flip()
            continue

        # 1. MENU INICIAL (TELA DE ABERTURA)
        if estado == "menu":
            audio.tocar_musica("menu")
            tela.fill((15, 15, 25))

            # Fundo escurecido da arena
            desenhar_cenario_ringue(tela)
            overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
            overlay.fill((10, 10, 20, 140))
            tela.blit(overlay, (0, 0))

            # Cordas e luzes do topo
            pygame.draw.line(tela, (220, 50, 50), (40, 120), (LARGURA - 40, 120), 4)
            pygame.draw.line(tela, BRANCO, (40, 138), (LARGURA - 40, 138), 4)
            pygame.draw.line(tela, (50, 90, 220), (40, 156), (LARGURA - 40, 156), 4)

            # Título principal / Logo
            logo_img = carregar_logo()
            if logo_img:
                rect_logo = logo_img.get_rect(center=(cx, 75))
                tela.blit(logo_img, rect_logo)
            else:
                texto(tela, fontes["titulo"], TITULO, (cx, 55), AMARELO_DESTAQUE)
                texto(tela, fontes["pequena"], "O TORNEIO DO HUMOR BRASILEIRO (3 LUTAS)", (cx, 95), BRANCO)

            # Os 3 lutadores em fila respirando (usando os novos sprites autênticos)
            w_card, h_card = 150, 200
            offset_respiro = int(math.sin(tempo_jogo * 4.0) * 3)

            # Carrega frames atualizados dos 3 lutadores
            ini_porchat_temp = Inimigo(LUTADORES[0])
            ini_gentili_temp = Inimigo(LUTADORES[1])
            ini_whind_temp = Inimigo(LUTADORES[2])

            f_p = ini_porchat_temp.obter_frame_atual()
            f_g = ini_gentili_temp.obter_frame_atual()
            f_w = ini_whind_temp.obter_frame_atual()

            spr_porchat = pygame.transform.scale(f_p, (w_card, h_card)) if f_p else pygame.transform.scale(obter_sprite_lutador("Seu Porchat", "espera")["normal"], (w_card, h_card))
            spr_gentili = pygame.transform.scale(f_g, (w_card, h_card)) if f_g else pygame.transform.scale(obter_sprite_lutador("Mestre Gentili", "espera")["normal"], (w_card, h_card))
            spr_whind = pygame.transform.scale(f_w, (w_card, h_card)) if f_w else pygame.transform.scale(obter_sprite_lutador("Rei Whind", "espera")["normal"], (w_card, h_card))

            posicoes_x = [cx - 240, cx, cx + 240]
            tela.blit(spr_porchat, spr_porchat.get_rect(center=(posicoes_x[0], 210 + offset_respiro)))
            tela.blit(spr_gentili, spr_gentili.get_rect(center=(posicoes_x[1], 210 - offset_respiro)))
            tela.blit(spr_whind, spr_whind.get_rect(center=(posicoes_x[2], 210 + offset_respiro)))

            texto(tela, fontes["pequena"], "1. Seu Porchat", (posicoes_x[0], 320), (230, 180, 60))
            texto(tela, fontes["pequena"], "2. Mestre Gentili", (posicoes_x[1], 320), (90, 140, 220))
            texto(tela, fontes["pequena"], "3. Rei Whind (Chefe)", (posicoes_x[2], 320), (170, 90, 210))

            # Menu com botões retro-pixel
            for i, btn in enumerate(botoes_menu):
                btn.selecionado = (i == opcao_menu)
                btn.desenhar(tela, tempo_jogo)

                # Cursor de luva de boxe animado
                if btn.selecionado:
                    desenhar_luva_cursor(tela, btn.rect.left - 10, btn.rect.centery, espelhada=False, tempo=tempo_jogo)
                    desenhar_luva_cursor(tela, btn.rect.right + 38, btn.rect.centery, espelhada=True, tempo=tempo_jogo)

            # Diálogo de confirmação de saída (se acionado por ESC)
            if confirmando_sair:
                surf_conf = pygame.Surface((360, 100), pygame.SRCALPHA)
                surf_conf.fill((10, 10, 20, 240))
                tela.blit(surf_conf, (cx - 180, 370))
                pygame.draw.rect(tela, (255, 60, 60), (cx - 180, 370, 360, 100), 2, border_radius=6)
                texto(tela, fontes["media"], "SAIR DO JOGO?", (cx, 400), AMARELO_DESTAQUE)
                texto(tela, fontes["pequena"], "[S] SIM     |     [N] NÃO", (cx, 435), BRANCO)

            # Rodapé e Créditos
            texto(tela, fontes["pequena"], CREDITOS, (cx, 575), (140, 140, 160))
            desenhar_hud_audio(tela, fontes)

        # 2. TELA DE CONTROLES
        elif estado == "controles":
            tela_controles(tela, fontes, botao_voltar_controles, tempo_jogo)
            desenhar_hud_audio(tela, fontes)

        # 3. SISTEMA DE APRESENTAÇÃO DO OPONENTE (RETRATO EM DESTAQUE)
        elif estado == "apresentacao":
            if apresentacao_atual:
                apresentacao_atual.atualizar(dt)
                apresentacao_atual.desenhar(tela, fontes)
                desenhar_hud_audio(tela, fontes)

                # Após a apresentação, transição suave para a arena com o taunt
                if apresentacao_atual.concluido:
                    estado = "taunt"
                    taunt_atual = Taunt(inimigo, jogador)

        # 4. INTRODUÇÃO DA LUTA (VERSUS CLÁSSICO)
        elif estado == "intro":
            timer_intro -= dt
            tela.fill(COR_INTRO)

            spr_apres = obter_sprite_lutador(inimigo.dados["nome"], "espera")["normal"]
            tela.blit(spr_apres, spr_apres.get_rect(center=(cx, 160)))

            texto(tela, fontes["grande"], inimigo.dados["nome"], (cx, 270), inimigo.dados["cor"])
            texto(tela, fontes["media"], f"Inspirado em {inimigo.dados['inspirado_em']}", (cx, 320))
            texto(tela, fontes["pequena"], f"Luta {indice + 1} de {len(LUTADORES)}", (cx, 355), CINZA_CLARO)

            desenhar_balao_fala(tela, fontes, inimigo.dados["frase_intro"], inimigo.dados["nome"], 400)
            texto(tela, fontes["pequena"], "Pressione ESPAÇO ou ENTER para avançar!", (cx, 520), CINZA_CLARO)
            desenhar_hud_audio(tela, fontes)

            if timer_intro <= 0:
                estado = "taunt"
                taunt_atual = Taunt(inimigo, jogador)

        # 4. PROVOCAÇÃO NO RINGUE (TAUNT)
        elif estado == "taunt":
            if taunt_atual:
                taunt_atual.atualizar(dt)
                taunt_atual.desenhar(tela, fontes)
                desenhar_hud_audio(tela, fontes)

                if taunt_atual.concluido:
                    estado = "luta"
                    tipo_mus = "chefe" if "Whind" in inimigo.dados["nome"] else "normal"
                    audio.tocar_musica(tipo_mus)

        # 5. COMBATE EM TEMPO REAL
        elif estado == "luta":
            # Leitura contínua das teclas de esquiva lateral
            teclas = pygame.key.get_pressed()
            esquerda = teclas[pygame.K_LEFT] or teclas[pygame.K_a]
            direita = teclas[pygame.K_RIGHT] or teclas[pygame.K_d]
            tempo_proxima_esquiva = max(0.0, tempo_proxima_esquiva - dt)
            direcao = -1 if esquerda and not direita else 1 if direita and not esquerda else 0
            if direcao != jogador.posicao and tempo_proxima_esquiva <= 0:
                jogador.posicao = direcao
                tempo_proxima_esquiva = 0.28

            jogador.atualizar(dt)
            inimigo.atualizar(dt, jogador)
            desenhar_luta(tela, fontes, jogador, inimigo, tempo_jogo)
            desenhar_hud_audio(tela, fontes)

            if jogador.vida <= 0:
                estado = "derrota"
                audio.parar_musica()
                audio.tocar_som("derrota")
            elif inimigo.vida <= 0:
                estado = "nocaute"
                timer_nocaute = 1.5
                audio.parar_musica()
                audio.tocar_som("nocaute")

        elif estado == "nocaute":
            inimigo.atualizar(dt, jogador)
            desenhar_luta(tela, fontes, jogador, inimigo, tempo_jogo)
            desenhar_hud_audio(tela, fontes)
            timer_nocaute -= dt
            if timer_nocaute <= 0:
                estado = "vitoria_round"
                timer_vitoria = 7.0

        # 6. VITÓRIA DO ROUND
        elif estado == "vitoria_round":
            timer_vitoria -= dt
            tela.fill((15, 25, 20))

            frame_derrota_real = inimigo.obter_frame_atual() if hasattr(inimigo, "obter_frame_atual") else None
            if frame_derrota_real is not None:
                limite = (210, 300)
                escala = min(limite[0] / frame_derrota_real.get_width(), limite[1] / frame_derrota_real.get_height(), 1.0)
                figura_derrotada = pygame.transform.scale(frame_derrota_real, (int(frame_derrota_real.get_width() * escala), int(frame_derrota_real.get_height() * escala)))
                tela.blit(figura_derrotada, figura_derrotada.get_rect(center=(cx + 300, 245)))
            else:
                spr_derrota = obter_sprite_lutador(inimigo.dados["nome"], "queda")["normal"]
                spr_derrota = pygame.transform.smoothscale(spr_derrota, (160, 210))
                tela.blit(spr_derrota, spr_derrota.get_rect(center=(cx + 300, 245)))

            texto(tela, fontes["grande"], "VITÓRIA!", (cx, 270), (80, 240, 100))
            texto(tela, fontes["media"], f"{inimigo.dados['nome']} foi nocauteado!", (cx, 320))

            desenhar_balao_fala(tela, fontes, inimigo.dados["frase_derrota"], inimigo.dados["nome"], 380)
            texto(tela, fontes["pequena"], "Pressione ESPAÇO para a próxima luta...", (cx, 500), CINZA_CLARO)
            desenhar_hud_audio(tela, fontes)

            if timer_vitoria <= 0:
                indice += 1
                if indice >= len(LUTADORES):
                    estado = "fim"
                    audio.tocar_som("vitoria")
                else:
                    jogador.vida = min(100, jogador.vida + 35)
                    inimigo = Inimigo(LUTADORES[indice])
                    estado = "apresentacao"
                    apresentacao_atual = TelaApresentacao(inimigo, indice + 1, len(LUTADORES))

        # 7. DERROTA DO JOGADOR
        elif estado == "derrota":
            tela.fill(COR_DERROTA)
            texto(tela, fontes["grande"], "NOCAUTE!", (cx, 230), (255, 80, 80))
            texto(tela, fontes["media"], "Você foi ao chão!", (cx, 290))
            texto(tela, fontes["pequena"], "Pressione [R] para tentar novamente  |  [ESC] Voltar ao Menu", (cx, 360), CINZA_CLARO)
            desenhar_hud_audio(tela, fontes)

        # 8. VITÓRIA FINAL / CAMPEÃO (DERROTOU REI WHIND)
        elif estado == "fim":
            tela.fill(COR_VITORIA)
            texto(tela, fontes["grande"], "CAMPEÃO SUPREMO!", (cx, 210), AMARELO_DESTAQUE)
            texto(tela, fontes["media"], "Você derrotou todos os comediantes e o lendário Rei Whind!", (cx, 275))
            texto(tela, fontes["pequena"], "O cinturão definitivo do humor é seu!", (cx, 330), BRANCO)
            texto(tela, fontes["pequena"], "Pressione [R] para jogar novamente  |  [ESC] Voltar ao Menu", (cx, 400), CINZA_CLARO)
            desenhar_hud_audio(tela, fontes)

        pygame.display.flip()


if __name__ == "__main__":
    main()
