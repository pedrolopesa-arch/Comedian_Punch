import os
import math
import random
import pygame
from config import LARGURA, ALTURA, BRANCO, PRETO, CINZA_ESCURO, CINZA_CLARO, AMARELO_DESTAQUE, VERDE_VIDA, VERMELHO_VIDA, TAUNT_PULAVEL
from audio import audio
from sprites import obter_sprite_lutador, obter_sprite_jogador, texto, desenhar_cenario_ringue
from animacoes import carregar_retrato_lutador


class TelaApresentacao:
    """Etapa 4 — Sistema de Apresentação dos Oponentes
    Exibe o retrato individual do oponente em destaque antes da animação de taunt.
    - Fundo escurecido com transição gradual (fade-in).
    - Retrato do adversário em destaque respeitando a proporção original sem distorção.
    - Nome do lutador e número da luta (ex: 'LUTA 1 DE 3').
    - Frase de efeito ou subtítulo com estilo arcade retrô.
    - Duração de 2.5 a 3.0 segundos com transição suave para a arena.
    """
    def __init__(self, inimigo, indice_luta, total_lutas):
        self.inimigo = inimigo
        self.indice_luta = indice_luta
        self.total_lutas = total_lutas
        self.dados = inimigo.dados
        self.nome = self.dados["nome"]
        self.inspirado = self.dados.get("inspirado_em", "")
        self.cor_tema = self.dados.get("cor", AMARELO_DESTAQUE)

        self.tempo = 0.0
        self.duracao = 4.0
        self.concluido = False

        # Carrega o retrato individual autêntico
        self.retrato = carregar_retrato_lutador(self.nome, largura_alvo=380, altura_alvo=440)
        self.tocou_som = False
        self.animacao_taunt = inimigo.animacoes.get("taunt")
        self.repeticoes_taunt = 0
        if self.animacao_taunt:
            self.animacao_taunt.resetar()
            self.animacao_taunt.loop = False

    def pular(self):
        """Permite avançar após 0.8s se o jogador pressionar ESPAÇO ou ENTER."""
        if self.tempo >= 3.5:
            self.concluido = True

    def atualizar(self, dt):
        self.tempo += dt
        if self.animacao_taunt and self.repeticoes_taunt < 3:
            self.animacao_taunt.atualizar(dt)
            if self.animacao_taunt.finalizada:
                self.repeticoes_taunt += 1
                if self.repeticoes_taunt < 3:
                    self.animacao_taunt.resetar()
        if not self.tocou_som:
            audio.tocar_som("aviso_golpe")
            self.tocou_som = True

        if self.tempo >= self.duracao:
            self.concluido = True

    def desenhar(self, tela: pygame.Surface, fontes: dict):
        cx = LARGURA // 2
        cy = ALTURA // 2

        # 1. Fundo do ringue escurecido
        desenhar_cenario_ringue(tela)
        fade_alpha = min(235, int((self.tempo / 0.5) * 235))
        overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        overlay.fill((8, 8, 18, fade_alpha))
        tela.blit(overlay, (0, 0))

        # Faixas gráficas retrô de fundo com a cor temática do lutador
        faixa_h = 240
        surf_faixa = pygame.Surface((LARGURA, faixa_h), pygame.SRCALPHA)
        surf_faixa.fill((*self.cor_tema[:3], 35))
        tela.blit(surf_faixa, (0, cy - faixa_h // 2))

        pygame.draw.line(tela, self.cor_tema, (0, cy - faixa_h // 2), (LARGURA, cy - faixa_h // 2), 3)
        pygame.draw.line(tela, self.cor_tema, (0, cy + faixa_h // 2), (LARGURA, cy + faixa_h // 2), 3)

        # 2. Retrato em destaque com animação de entrada (slide suave da esquerda para o centro)
        prog_slide = min(1.0, self.tempo / 0.6)
        # Ease out cubic
        ease = 1.0 - math.pow(1.0 - prog_slide, 3)

        pos_retrato_x = int(-200 + ease * 420)
        pos_retrato_y = cy

        if self.retrato is not None:
            rect_ret = self.retrato.get_rect(center=(pos_retrato_x, pos_retrato_y))
            # Moldura estilizada ao redor do retrato
            moldura_rect = rect_ret.inflate(14, 14)
            pygame.draw.rect(tela, (30, 30, 45), moldura_rect, border_radius=8)
            pygame.draw.rect(tela, self.cor_tema, moldura_rect, 3, border_radius=8)
            pygame.draw.rect(tela, BRANCO, moldura_rect.inflate(-4, -4), 1, border_radius=6)
            tela.blit(self.retrato, rect_ret)
        else:
            # Fallback seguro caso imagem de retrato não esteja disponível
            spr = obter_sprite_lutador(self.nome, "espera")["normal"]
            tela.blit(spr, spr.get_rect(center=(pos_retrato_x, pos_retrato_y)))

        # 3. Informações do adversário em destaque no lado direito
        pos_info_x = int(LARGURA + 200 - ease * 430)

        # Número da Luta / Fase
        texto_luta = f"★ LUTA {self.indice_luta} DE {self.total_lutas} ★"
        if "Whind" in self.nome:
            texto_luta = f"★ GRANDE FINAL (CHEFE SUPREMO) ★"
        texto(tela, fontes["media"], texto_luta, (pos_info_x, cy - 110), AMARELO_DESTAQUE)

        # Nome imponente do personagem
        fonte_nome = fontes["grande"]
        texto(tela, fonte_nome, self.nome.upper(), (pos_info_x, cy - 45), self.cor_tema)

        # Inspiração / subtítulo
        texto(tela, fontes["media"], f"Inspirado em {self.inspirado}", (pos_info_x, cy + 15), BRANCO)

        # Mostra a provocaÃ§Ã£o real enquanto a ficha do oponente permanece na tela.
        frame_taunt = self.animacao_taunt.obter_frame() if self.animacao_taunt else None
        if frame_taunt is not None:
            fator = min(130 / frame_taunt.get_width(), 155 / frame_taunt.get_height(), 1.0)
            tamanho = (max(1, int(frame_taunt.get_width() * fator)), max(1, int(frame_taunt.get_height() * fator)))
            mini_taunt = pygame.transform.scale(frame_taunt, tamanho)
            tela.blit(mini_taunt, mini_taunt.get_rect(center=(cx + 10, cy + 170)))
            texto(tela, fontes["pequena"], "TAUNT", (cx + 10, cy + 265), self.cor_tema)

        # Vida e Dificuldade
        texto(tela, fontes["pequena"], f"HP: {self.dados['vida']}  |  Força: {self.dados.get('dano', 10)} DMG", (pos_info_x, cy + 55), CINZA_CLARO)

        # Instrução sutil
        texto(tela, fontes["pequena"], "Pressione ESPAÇO ou ENTER para avançar", (pos_info_x, cy + 115), (160, 160, 180))



class Botao:
    """Botão reutilizável em estilo retrô pixel-art com bisel e estados.
    Suporta: normal, selecionado (pulsação e destaque) e pressionado (offset de 2px).
    Texto com sombra de 2px.
    """
    def __init__(self, texto_btn: str, fonte: pygame.font.Font, rect: pygame.Rect,
                 cor_fundo=(40, 45, 70), cor_borda=AMARELO_DESTAQUE, cor_texto=BRANCO):
        self.texto = texto_btn
        self.fonte = fonte
        self.rect = pygame.Rect(rect)
        self.cor_fundo = cor_fundo
        self.cor_borda = cor_borda
        self.cor_texto = cor_texto
        self.selecionado = False
        self.pressionado = False

    def desenhar(self, tela: pygame.Surface, tempo=0.0):
        # Deslocamento se pressionado
        dy = 2 if self.pressionado else 0
        r = self.rect.move(0, dy)

        # Fundo do botão com paleta retro
        if self.selecionado:
            fundo = (60, 80, 130)
            cor_txt = AMARELO_DESTAQUE
        else:
            fundo = self.cor_fundo
            cor_txt = self.cor_texto

        pygame.draw.rect(tela, fundo, r)

        # Bisel pixelado: borda clara em cima e esquerda, escura embaixo e direita
        cor_clara = (min(255, fundo[0] + 55), min(255, fundo[1] + 55), min(255, fundo[2] + 55))
        cor_escura = (max(0, fundo[0] - 30), max(0, fundo[1] - 30), max(0, fundo[2] - 30))

        # Topo e Esquerda (Claro)
        pygame.draw.line(tela, cor_clara, (r.left, r.top), (r.right - 1, r.top), 3)
        pygame.draw.line(tela, cor_clara, (r.left, r.top), (r.left, r.bottom - 1), 3)
        # Base e Direita (Escuro)
        pygame.draw.line(tela, cor_escura, (r.left, r.bottom - 2), (r.right - 1, r.bottom - 2), 3)
        pygame.draw.line(tela, cor_escura, (r.right - 2, r.top), (r.right - 2, r.bottom - 1), 3)

        # Borda externa decorativa
        cor_borda_atual = AMARELO_DESTAQUE if self.selecionado else (80, 85, 110)
        pygame.draw.rect(tela, cor_borda_atual, r, 2)

        # Texto com sombra de 2px
        sombra = self.fonte.render(self.texto, True, PRETO)
        txt_sombra_rect = sombra.get_rect(center=(r.centerx + 2, r.centery + 2))
        tela.blit(sombra, txt_sombra_rect)

        # Texto com leve pulsação de escala se selecionado
        img_txt = self.fonte.render(self.texto, True, cor_txt)
        txt_rect = img_txt.get_rect(center=r.center)
        tela.blit(img_txt, txt_rect)

    def tratar_evento(self, evento: pygame.event.Event) -> bool:
        """Trata cliques de mouse diretamente no botão. Retorna True se clicado."""
        if evento.type == pygame.MOUSEMOTION:
            if self.rect.collidepoint(evento.pos):
                self.selecionado = True
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.rect.collidepoint(evento.pos):
                self.pressionado = True
        elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            if self.pressionado and self.rect.collidepoint(evento.pos):
                self.pressionado = False
                return True
            self.pressionado = False
        return False


def carregar_logo():
    """Carrega o logotipo oficial (assets/logo comedian punch/logo_hd.png ou assets/ui/logo.png)."""
    caminhos = [
        os.path.join("assets", "logo comedian punch", "logo_hd.png"),
        os.path.join("assets", "ui", "logo.png")
    ]
    for c in caminhos:
        if os.path.exists(c):
            try:
                logo = pygame.image.load(c)
                if pygame.display.get_surface() is not None:
                    logo = logo.convert_alpha()
                largura_alvo = 520
                escala = largura_alvo / logo.get_width()
                nova_altura = int(logo.get_height() * escala)
                return pygame.transform.smoothscale(logo, (largura_alvo, nova_altura))
            except Exception:
                pass

    fonte = pygame.font.Font(None, 80)
    return fonte.render('COMEDIAN PUNCH', True, AMARELO_DESTAQUE)


def desenhar_luva_cursor(tela: pygame.Surface, x: int, y: int, espelhada: bool = False, tempo: float = 0.0):
    """Desenha por código um cursor de luva de boxe pixelada vermelha com contorno escuro que balança levemente."""
    balanco = int(math.sin(tempo * 8.0) * 3)
    surf = pygame.Surface((28, 28), pygame.SRCALPHA)
    # Contorno escuro da luva
    pygame.draw.ellipse(surf, (40, 10, 10), (2, 2, 24, 22))
    # Preenchimento vermelho
    pygame.draw.ellipse(surf, (225, 35, 30), (4, 4, 20, 18))
    # Polegar da luva
    pygame.draw.ellipse(surf, (240, 60, 50), (16 if not espelhada else 4, 6, 8, 8))
    # Brilho
    pygame.draw.circle(surf, (255, 140, 140), (8 if not espelhada else 18, 8), 3)
    # Punho/atadura branca
    pygame.draw.rect(surf, BRANCO, (6, 20, 16, 6), border_radius=2)
    pygame.draw.rect(surf, (50, 50, 60), (6, 20, 16, 6), 1, border_radius=2)

    if espelhada:
        surf = pygame.transform.flip(surf, True, False)

    pos_y = y - 14 + balanco
    pos_x = x - (28 if not espelhada else 0)
    tela.blit(surf, (pos_x, pos_y))


class Taunt:
    """Gerencia a sequência completa de provocação no início da luta.
    Fases:
    1. Entrada (0.8s): arena escurece um pouco, animação de entrada do lutador.
    2. Provocação: balão de fala com texto letra a letra (efeito máquina de escrever com bip).
    3. Pausa dramática (0.4s), "!" amarelo piscando, "ba-dum-tss" e JANELA DE RESPOSTA.
       - ESPAÇO/J na janela: ganha bônus de vida, atrasa o 1º ataque do inimigo, plateia ri ("HA HA HA").
       - ESPAÇO/J antes: "CEDO DEMAIS!", soco travado por 0.5s.
       - Nada: segue normal.
    4. Contagem final "PREPARAR... LUTAR!" (1s) e encerramento.
    """
    def __init__(self, inimigo, jogador):
        self.inimigo = inimigo
        self.jogador = jogador
        self.dados = inimigo.dados.get("taunt", {
            "duracao": 3.0,
            "janela": 0.8,
            "bonus_vida": 10,
            "atraso_primeiro_ataque": 0.0,
            "sprites": ["espera"],
            "efeito": "risada",
            "frase": inimigo.dados.get("frase_intro", "Prepare-se para o combate!")
        })
        self.frase = self.dados.get("frase", inimigo.dados.get("frase_intro", "Vou te nocautear!"))
        self.duracao_total = self.dados.get("duracao", 3.5)
        self.janela_resposta = self.dados.get("janela", 0.8)
        self.bonus_vida = self.dados.get("bonus_vida", 10)
        self.atraso_ataque = self.dados.get("atraso_primeiro_ataque", 0.0)
        self.efeito = self.dados.get("efeito", "risada")

        # Estado da animação
        self.tempo = 0.0
        self.tempo_entrada = 0.8
        self.tempo_pausa_pre_remate = 0.4
        self.concluido = False
        self.letras_reveladas = 0
        self.ultimo_bip_letra = 0

        # Controle da Janela de Resposta
        self.hora_fim_fala = 0.0
        self.hora_inicio_janela = 0.0
        self.hora_fim_janela = 0.0
        self.tocou_badum = False
        self.status_resposta = None  # None, "sucesso", "cedo", "expirou"
        self.texto_feedback = ""
        self.timer_feedback = 0.0

        # Pós-janela: Contagem "PREPARAR... LUTAR!"
        self.tempo_contagem = 0.0
        self.tocou_apito = False
        self.tocou_lutar = False

        # Flashes de câmera aleatórios da plateia
        self.flashes = []

    def pular(self):
        """Pula o taunt se permitido (após 1.0s)."""
        if TAUNT_PULAVEL and self.tempo >= 1.0:
            self.concluido = True

    def responder(self):
        """Chamado quando o jogador aperta ESPAÇO ou J."""
        if self.status_resposta is not None:
            return  # já respondeu

        # Se a janela ainda não começou (ou ainda nem começou a frase / nem abriu a janela)
        if self.hora_inicio_janela == 0.0 or self.tempo < self.hora_inicio_janela:
            self.status_resposta = "cedo"
            self.texto_feedback = "CEDO DEMAIS!"
            self.timer_feedback = 1.2
            audio.tocar_som("resposta_errada")
            self.jogador.travar_soco(0.5)
        # Dentro da janela de resposta
        elif self.hora_inicio_janela <= self.tempo <= self.hora_fim_janela:
            self.status_resposta = "sucesso"
            self.texto_feedback = "BOA RESPOSTA!"
            self.timer_feedback = 1.4
            audio.tocar_som("resposta_certa")
            audio.tocar_som("risada")
            # Aplica bônus
            self.jogador.vida = min(100, self.jogador.vida + self.bonus_vida)
            if self.atraso_ataque > 0:
                self.inimigo.aplicar_atraso_primeiro_ataque(self.atraso_ataque)

    def atualizar(self, dt):
        self.tempo += dt
        # Gera flashes de plateia ocasionais
        if random.random() < 0.10:
            self.flashes.append({
                "x": random.randint(30, LARGURA - 30),
                "y": random.randint(80, 200),
                "timer": 0.08
            })
        for f in self.flashes:
            f["timer"] -= dt
        self.flashes = [f for f in self.flashes if f["timer"] > 0]

        # 1. Fase da digitação da frase (efeito máquina de escrever)
        if self.tempo > self.tempo_entrada:
            tempo_decorrido_texto = self.tempo - self.tempo_entrada
            total_letras = len(self.frase)
            # Revela ~26 letras por segundo
            esperadas = min(total_letras, int(tempo_decorrido_texto * 26))
            if esperadas > self.letras_reveladas:
                self.letras_reveladas = esperadas
                if self.tempo - self.ultimo_bip_letra >= 0.045:
                    audio.tocar_som("bip_letra")
                    self.ultimo_bip_letra = self.tempo

            # Se acabou as letras e ainda não marcou horas de transição
            if self.letras_reveladas >= total_letras and self.hora_fim_fala == 0.0:
                self.hora_fim_fala = self.tempo
                self.hora_inicio_janela = self.hora_fim_fala + self.tempo_pausa_pre_remate
                self.hora_fim_janela = self.hora_inicio_janela + self.janela_resposta

        # 2. Ao atingir o início da janela de resposta: toca ba-dum-tss
        if self.hora_inicio_janela > 0 and self.tempo >= self.hora_inicio_janela:
            if not self.tocou_badum:
                audio.tocar_som("badum_tss")
                self.tocou_badum = True

        # 3. Se passou da janela e não respondeu
        if self.hora_fim_janela > 0 and self.tempo > self.hora_fim_janela and self.status_resposta is None:
            self.status_resposta = "expirou"

        # 4. Fase de Contagem "PREPARAR... LUTAR!" (1s após expirar janela ou responder)
        tempo_limite = max(self.duracao_total, (self.hora_fim_janela + 0.2 if self.hora_fim_janela > 0 else 999))
        if self.tempo >= tempo_limite:
            self.tempo_contagem += dt
            if not self.tocou_apito:
                audio.tocar_som("apito")
                self.tocou_apito = True

            if self.tempo_contagem >= 1.0:
                self.concluido = True

    def desenhar(self, tela: pygame.Surface, fontes: dict):
        cx = LARGURA // 2

        # Cenário de fundo
        desenhar_cenario_ringue(tela)

        # 1. Entrada: arena escurece um pouco (overlay semitransparente)
        overlay_escuro = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        overlay_escuro.fill((5, 5, 12, 110))
        tela.blit(overlay_escuro, (0, 0))

        # Flashes da plateia
        for f in self.flashes:
            pygame.draw.circle(tela, (255, 255, 230), (f["x"], f["y"]), 8)
            pygame.draw.circle(tela, BRANCO, (f["x"], f["y"]), 4)

        # 2. Renderização do Lutador com sua mecânica visual específica
        nome = self.inimigo.dados["nome"]
        pos_base_y = 175
        pos_y = pos_base_y
        pos_x = cx
        pose = "espera"

        # Efeitos especiais por lutador
        if "Porchat" in nome:
            # Cai de cima com bounce (ease-out com leve overshoot)
            if self.tempo < self.tempo_entrada:
                prog = min(1.0, self.tempo / self.tempo_entrada)
                # bounce easing
                pos_y = -100 + prog * (pos_base_y + 100)
                if prog >= 0.8:
                    pos_y += math.sin((prog - 0.8) / 0.2 * math.pi) * 15
            else:
                # Pulinhos alternando espera e defesa
                t_anim = self.tempo - self.tempo_entrada
                pos_y += int(abs(math.sin(t_anim * 8.0)) * -14)
                pose = "defesa" if int(t_anim * 4) % 2 == 1 else "espera"

        elif "Gentili" in nome:
            # Desliza pela lateral
            if self.tempo < self.tempo_entrada:
                prog = min(1.0, self.tempo / self.tempo_entrada)
                pos_x = -150 + prog * (cx + 150)
            else:
                pos_x = cx
            pose = "intro"  # gentili_b06_taunt com dedo apontado

        elif "Whind" in nome:
            # Holofote e desce de cima com tremor leve
            prog = min(1.0, self.tempo / self.tempo_entrada)
            pos_y = -80 + prog * (pos_base_y + 80)
            tremor = random.randint(-2, 2) if prog < 1.0 else 0
            pos_x = cx + tremor
            pos_y += tremor
            # Holofote cônico descendo sobre ele
            surf_holo = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
            pygame.draw.polygon(surf_holo, (255, 230, 100, 45), [
                (cx - 30, 0), (cx + 30, 0), (cx + 140, 480), (cx - 140, 480)
            ])
            tela.blit(surf_holo, (0, 0))
            # Aura dourada pulsante
            raio_aura = int(95 + 10 * math.sin(self.tempo * 12.0))
            surf_aura = pygame.Surface((raio_aura * 2, raio_aura * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf_aura, (255, 215, 0, 40), (raio_aura, raio_aura), raio_aura)
            tela.blit(surf_aura, surf_aura.get_rect(center=(pos_x, pos_y + 110)))

        # Desenha sprite do lutador com animação real de Taunt
        frame_taunt_real = None
        if hasattr(self.inimigo, "animacoes") and "taunt" in self.inimigo.animacoes:
            frame_taunt_real = self.inimigo.animacoes["taunt"].obter_frame()

        if frame_taunt_real is not None:
            rect_spr = frame_taunt_real.get_rect(center=(pos_x, pos_y + 110))
            tela.blit(frame_taunt_real, rect_spr)
        else:
            spr = obter_sprite_lutador(nome, pose)["normal"]
            rect_spr = spr.get_rect(center=(pos_x, pos_y + 110))
            tela.blit(spr, rect_spr)

        # Efeito de brilho na luva do Gentili no remate
        if "Gentili" in nome and self.tocou_badum:
            pisca = int(self.tempo * 16) % 2 == 0
            if pisca:
                pygame.draw.circle(tela, AMARELO_DESTAQUE, (pos_x + 95, pos_y + 115), 10)
                pygame.draw.circle(tela, BRANCO, (pos_x + 95, pos_y + 115), 5)

        # 3. Jogador: imóvel, de costas, esperando (usando novo sprite em guarda)
        frame_jog_real = None
        if hasattr(self.jogador, "obter_frame_atual"):
            frame_jog_real = self.jogador.obter_frame_atual()

        if frame_jog_real is not None:
            tela.blit(frame_jog_real, frame_jog_real.get_rect(center=(cx, 490)))
        else:
            spr_jog = obter_sprite_jogador("espera")["normal"]
            tela.blit(spr_jog, spr_jog.get_rect(center=(cx, 490)))

        # 4. Balão de fala pixel art (fundo creme, borda escura, rabicho)
        if self.tempo > self.tempo_entrada and self.letras_reveladas > 0:
            texto_visivel = self.frase[:self.letras_reveladas]
            balao_w, balao_h = 660, 72
            bx = cx - balao_w // 2
            by = 310

            # Sombra do balão
            pygame.draw.rect(tela, (20, 20, 30), (bx + 3, by + 3, balao_w, balao_h), border_radius=6)
            # Fundo creme
            pygame.draw.rect(tela, (255, 248, 220), (bx, by, balao_w, balao_h), border_radius=6)
            # Borda escura
            pygame.draw.rect(tela, (40, 30, 20), (bx, by, balao_w, balao_h), 3, border_radius=6)

            # Rabicho apontando para o lutador
            pontos_rabicho = [(cx - 15, by), (cx, by - 16), (cx + 15, by)]
            pygame.draw.polygon(tela, (255, 248, 220), pontos_rabicho)
            pygame.draw.line(tela, (40, 30, 20), (cx - 15, by), (cx, by - 16), 3)
            pygame.draw.line(tela, (40, 30, 20), (cx + 15, by), (cx, by - 16), 3)

            # Texto em máquina de escrever dentro do balão
            texto(tela, fontes["pequena"], f'"{texto_visivel}"', (cx, by + 36), (20, 20, 30), sombra=False)

        # 5. Janela de Resposta: "!" amarelo piscando
        if self.hora_inicio_janela > 0 and self.hora_inicio_janela <= self.tempo <= self.hora_fim_janela:
            if self.status_resposta is None:
                pisca_excl = int(self.tempo * 12) % 2 == 0
                cor_excl = (255, 230, 0) if pisca_excl else (255, 90, 0)
                fonte_excl = pygame.font.Font(None, 84)
                texto(tela, fonte_excl, "!", (cx, 260), cor_excl)
                texto(tela, fontes["pequena"], "APERTE [ESPAÇO] OU [J] AGORA!", (cx, 290), AMARELO_DESTAQUE)

        # 6. Feedback visual da resposta
        if self.status_resposta == "sucesso":
            # "BOA RESPOSTA!" e plateia rindo "HA HA HA"
            texto(tela, fontes["media"], "★ BOA RESPOSTA! ★", (cx, 250), VERDE_VIDA)
            texto(tela, fontes["pequena"], f"+{self.bonus_vida} VIDA! PRIMEIRO ATAQUE ATRASADO!", (cx, 280), AMARELO_DESTAQUE)

            # Riso da plateia "HA HA HA"
            for i, offset in enumerate([-220, -90, 70, 200]):
                y_riso = 160 + (i % 2) * 20
                texto(tela, fontes["media"], "HA HA HA!", (cx + offset, y_riso), (255, 230, 100))

        elif self.status_resposta == "cedo":
            texto(tela, fontes["media"], "CEDO DEMAIS!", (cx, 250), VERMELHO_VIDA)
            texto(tela, fontes["pequena"], "SEM BÔNUS | SOCO TRAVADO POR 0.5s!", (cx, 280), (255, 120, 120))

        # 7. Contagem "PREPARAR... LUTAR!"
        if self.tempo_contagem > 0:
            if self.tempo_contagem < 0.5:
                texto(tela, fontes["grande"], "PREPARAR...", (cx, 250), AMARELO_DESTAQUE)
            else:
                texto(tela, fontes["grande"], "LUTAR!", (cx, 250), VERDE_VIDA)

        # Dica de pulo no rodapé
        if TAUNT_PULAVEL and self.tempo >= 1.0 and not self.concluido:
            texto(tela, fontes["pequena"], "[ENTER] Pular Provocação", (LARGURA - 120, 580), CINZA_CLARO)


def desenhar_tecla(tela: pygame.Surface, fonte: pygame.font.Font, x: int, y: int, rotulo: str, w=38, h=30):
    """Renderiza uma caixinha estilo tecla física de teclado com bisel pixelado."""
    rect = pygame.Rect(x, y, w, h)
    cor_fundo = (50, 55, 75)
    pygame.draw.rect(tela, cor_fundo, rect, border_radius=4)
    # Bisel claro acima/esq, escuro abaixo/dir
    pygame.draw.line(tela, (140, 150, 185), (rect.left, rect.top), (rect.right - 1, rect.top), 2)
    pygame.draw.line(tela, (140, 150, 185), (rect.left, rect.top), (rect.left, rect.bottom - 1), 2)
    pygame.draw.line(tela, (25, 25, 35), (rect.left, rect.bottom - 1), (rect.right - 1, rect.bottom - 1), 2)
    pygame.draw.line(tela, (25, 25, 35), (rect.right - 1, rect.top), (rect.right - 1, rect.bottom - 1), 2)
    texto(tela, fonte, rotulo, rect.center, BRANCO, sombra=False)


def desenhar_seta_poligono(tela: pygame.Surface, x: int, y: int, direcao: str, w=30, h=30):
    """Desenha teclas de setas com polígonos direcionais (pygame.draw.polygon)."""
    rect = pygame.Rect(x, y, w, h)
    cor_fundo = (50, 55, 75)
    pygame.draw.rect(tela, cor_fundo, rect, border_radius=4)
    pygame.draw.line(tela, (140, 150, 185), (rect.left, rect.top), (rect.right - 1, rect.top), 2)
    pygame.draw.line(tela, (140, 150, 185), (rect.left, rect.top), (rect.left, rect.bottom - 1), 2)
    pygame.draw.line(tela, (25, 25, 35), (rect.left, rect.bottom - 1), (rect.right - 1, rect.bottom - 1), 2)
    pygame.draw.line(tela, (25, 25, 35), (rect.right - 1, rect.top), (rect.right - 1, rect.bottom - 1), 2)

    cx, cy = rect.center
    tam = 6
    if direcao == "esq":
        pontos = [(cx + tam, cy - tam), (cx + tam, cy + tam), (cx - tam, cy)]
    elif direcao == "dir":
        pontos = [(cx - tam, cy - tam), (cx - tam, cy + tam), (cx + tam, cy)]
    elif direcao == "cima":
        pontos = [(cx - tam, cy + tam), (cx + tam, cy + tam), (cx, cy - tam)]
    elif direcao == "baixo":
        pontos = [(cx - tam, cy - tam), (cx + tam, cy - tam), (cx, cy + tam)]
    else:
        pontos = [(cx, cy)]

    pygame.draw.polygon(tela, AMARELO_DESTAQUE, pontos)


def tela_controles(tela: pygame.Surface, fontes: dict, botao_voltar: Botao, tempo=0.0):
    """Renderiza a tela completa de controles e dicas de combate ('COMO LUTAR')."""
    tela.fill((15, 15, 25))
    cx = LARGURA // 2

    # Painel central semitransparente com moldura pixelada
    largura_painel, altura_painel = 740, 510
    painel = pygame.Rect(cx - largura_painel // 2, 25, largura_painel, altura_painel)

    surf_painel = pygame.Surface((largura_painel, altura_painel), pygame.SRCALPHA)
    surf_painel.fill((22, 24, 38, 230))
    tela.blit(surf_painel, painel.topleft)

    # Moldura pixelada com cantos duplos
    pygame.draw.rect(tela, AMARELO_DESTAQUE, painel, 3, border_radius=8)
    pygame.draw.rect(tela, (50, 60, 95), painel.inflate(-6, -6), 2, border_radius=6)

    # Título principal
    texto(tela, fontes["grande"], "CONTROLES", (cx, 60), AMARELO_DESTAQUE)

    # Linhas de comando mapeadas
    y_ini = 100
    fonte_tecla = fontes["pequena"]
    fonte_desc = fontes["pequena"]

    # 1. Esquiva Lateral
    desenhar_seta_poligono(tela, cx - 330, y_ini, "esq")
    desenhar_seta_poligono(tela, cx - 295, y_ini, "dir")
    desenhar_tecla(tela, fonte_tecla, cx - 250, y_ini, "A", 28, 30)
    desenhar_tecla(tela, fonte_tecla, cx - 218, y_ini, "D", 28, 30)
    texto(tela, fonte_desc, ": Desviar para o lado oposto do golpe", (cx + 50, y_ini + 15), BRANCO)

    # 2. Abaixar
    y_ini += 36
    desenhar_seta_poligono(tela, cx - 330, y_ini, "baixo")
    desenhar_tecla(tela, fonte_tecla, cx - 250, y_ini, "S", 28, 30)
    texto(tela, fonte_desc, ": Abaixar (esquiva de soco alto)", (cx + 30, y_ini + 15), BRANCO)

    # 3. Pular
    y_ini += 36
    desenhar_seta_poligono(tela, cx - 330, y_ini, "cima")
    desenhar_tecla(tela, fonte_tecla, cx - 250, y_ini, "W", 28, 30)
    texto(tela, fonte_desc, ": Pular (esquiva de soco baixo)", (cx + 30, y_ini + 15), BRANCO)

    # 4. Socar
    y_ini += 36
    desenhar_tecla(tela, fonte_tecla, cx - 330, y_ini, "ESPAÇO", 70, 30)
    desenhar_tecla(tela, fonte_tecla, cx - 250, y_ini, "J", 28, 30)
    texto(tela, fonte_desc, ": Socar quando oponente estiver tonto", (cx + 50, y_ini + 15), AMARELO_DESTAQUE)

    # 5. Provocação (Taunt) - Nova mecânica
    y_ini += 36
    desenhar_tecla(tela, fonte_tecla, cx - 330, y_ini, "ESPAÇO", 70, 30)
    texto(tela, fonte_desc, "no '!' da provocação = responder e ganhar vantagem", (cx + 70, y_ini + 15), (100, 240, 140))

    # 6. Teclas auxiliares: P, M, F11, ESC
    y_ini += 36
    desenhar_tecla(tela, fonte_tecla, cx - 330, y_ini, "P", 28, 30)
    texto(tela, fonte_desc, "Pausa  | ", (cx - 265, y_ini + 15), CINZA_CLARO)
    desenhar_tecla(tela, fonte_tecla, cx - 225, y_ini, "M", 28, 30)
    texto(tela, fonte_desc, "Mudo  | ", (cx - 165, y_ini + 15), CINZA_CLARO)
    desenhar_tecla(tela, fonte_tecla, cx - 125, y_ini, "F11", 38, 30)
    texto(tela, fonte_desc, "Tela Cheia  | ", (cx - 40, y_ini + 15), CINZA_CLARO)
    desenhar_tecla(tela, fonte_tecla, cx + 25, y_ini, "ESC", 42, 30)
    texto(tela, fonte_desc, "Voltar ao Menu", (cx + 125, y_ini + 15), (255, 120, 120))

    # Divisória
    pygame.draw.line(tela, (60, 70, 100), (cx - 320, 320), (cx + 320, 320), 2)

    # Bloco "COMO LUTAR" com 3 mini-ilustrações reais reduzidas
    texto(tela, fontes["media"], "COMO LUTAR", (cx, 338), AMARELO_DESTAQUE)

    # Ilustração 1: Porchat golpe/aviso
    from animacoes import carregar_sprites_porchat, carregar_sprites_danilo, carregar_sprites_whind
    _p_temp = carregar_sprites_porchat()
    _d_temp = carregar_sprites_danilo()
    _w_temp = carregar_sprites_whind()

    f1 = _p_temp["gancho_direito"].obter_frame() if "gancho_direito" in _p_temp else None
    spr_aviso = pygame.transform.scale(f1, (60, 80)) if f1 else pygame.transform.scale(obter_sprite_lutador("Seu Porchat", "aviso")["normal"], (60, 80))
    tela.blit(spr_aviso, (cx - 310, 360))
    texto(tela, fontes["pequena"], "1. Luva armada:", (cx - 160, 380), AMARELO_DESTAQUE)
    texto(tela, fontes["pequena"], "Desvie para o lado oposto", (cx - 160, 405), BRANCO)

    # Ilustração 2: Soco alto = abaixar / soco baixo = pular
    f2 = _d_temp["espera"].obter_frame() if "espera" in _d_temp else None
    spr_recup = pygame.transform.scale(f2, (60, 80)) if f2 else pygame.transform.scale(obter_sprite_lutador("Mestre Gentili", "espera")["normal"], (60, 80))
    tela.blit(spr_recup, (cx - 50, 360))
    texto(tela, fontes["pequena"], "2. Golpes Especiais:", (cx + 70, 380), AMARELO_DESTAQUE)
    texto(tela, fontes["pequena"], "Soco alto = S | Baixo = W", (cx + 70, 405), BRANCO)

    # Ilustração 3: Tonto = socar agora!
    f3 = _w_temp["recuperacao"].obter_frame() if "recuperacao" in _w_temp else None
    spr_tonto = pygame.transform.scale(f3, (60, 80)) if f3 else pygame.transform.scale(obter_sprite_lutador("Rei Whind", "recuperacao")["normal"], (60, 80))
    tela.blit(spr_tonto, (cx + 180, 360))
    texto(tela, fontes["pequena"], "3. Oponente Tonto:", (cx + 255, 380), VERDE_VIDA)
    texto(tela, fontes["pequena"], "Estrelas = SOCAR AGORA!", (cx + 255, 405), (255, 230, 100))

    # Botão Voltar desenhado no rodapé
    botao_voltar.desenhar(tela, tempo)
