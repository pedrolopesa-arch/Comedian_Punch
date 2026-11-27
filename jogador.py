from audio import audio
from animacoes import carregar_sprites_jogador

# Lógica e estado do jogador com suporte a sequências completas de animação

class Jogador:
    def __init__(self):
        self.vida = 100
        self.posicao = 0  # -1 esquerda, 0 centro, 1 direita
        self.cooldown = 0.0
        self.soco_timer = 0.0
        self.timer_flash = 0.0

        # Estados e cooldowns para pulo e abaixar
        self.abaixado = False
        self.pulando = False
        self.timer_acao_vertical = 0.0
        self.cooldown_vertical = 0.0

        # Controle de dano e queda
        self.em_dano = False
        self.timer_dano = 0.0
        self.em_queda = False

        # Tipo de soco executado ("meio", "alto")
        self.tipo_soco = "meio"

        # Carregador de animações
        self.animacoes = carregar_sprites_jogador(escala=2.2)
        self.animacao_atual = "guarda"

    def definir_animacao(self, nome_anim):
        if nome_anim != self.animacao_atual and nome_anim in self.animacoes:
            self.animacao_atual = nome_anim
            self.animacoes[nome_anim].resetar()

    def levar_dano(self, valor):
        """Aplica dano ao jogador, aciona flash branco, animação de dano e som."""
        self.vida = max(0, self.vida - valor)
        self.timer_flash = 0.20
        self.em_dano = True
        self.timer_dano = 0.35
        self.definir_animacao("dano")
        audio.tocar_som("dano_jogador")

        if self.vida <= 0:
            self.em_queda = True
            self.definir_animacao("queda")

    def travar_soco(self, segundos):
        """Trava o soco do jogador por uma penalidade (ex: responder cedo demais no taunt)."""
        self.cooldown = max(self.cooldown, segundos)

    def socar(self, inimigo, tipo="meio"):
        """Desfere um soco contra o oponente (médio ou alto). Não pode ser interrompido por dano."""
        if self.cooldown > 0 or self.abaixado or self.pulando or self.em_dano or self.em_queda:
            return

        self.tipo_soco = tipo
        self.soco_timer = 0.25
        nome_anim = "soco_alto" if tipo == "alto" else "soco_meio"
        self.definir_animacao(nome_anim)

        # Sincronização de colisão do golpe
        if inimigo.estado == "recuperacao":
            inimigo.levar_dano(8, aplicar_atordoamento=True)
            audio.tocar_som("soco_acerto")
            self.cooldown = 0.65
        else:
            audio.tocar_som("soco_ar")
            self.cooldown = 1.0  # soco no ar: recuperação mais longa

    def pular(self):
        """Executa um pulo para desviar de golpes baixos."""
        if self.cooldown_vertical <= 0 and not self.abaixado and self.soco_timer <= 0 and not self.em_dano and not self.em_queda:
            self.pulando = True
            self.abaixado = False
            self.timer_acao_vertical = 0.42
            self.cooldown_vertical = 0.55
            self.definir_animacao("pulo")

    def abaixar(self):
        """Abaixa para desviar de socos altos."""
        if self.cooldown_vertical <= 0 and not self.pulando and self.soco_timer <= 0 and not self.em_dano and not self.em_queda:
            self.abaixado = True
            self.pulando = False
            self.timer_acao_vertical = 0.42
            self.cooldown_vertical = 0.55
            self.definir_animacao("agachar")

    def atualizar(self, dt):
        """Atualiza os temporizadores de cooldowns, estados e quadros da animação do jogador."""
        self.cooldown = max(0.0, self.cooldown - dt)
        self.soco_timer = max(0.0, self.soco_timer - dt)
        self.timer_flash = max(0.0, self.timer_flash - dt)
        self.cooldown_vertical = max(0.0, self.cooldown_vertical - dt)

        # Atualiza timer de dano
        if self.em_dano:
            self.timer_dano -= dt
            if self.timer_dano <= 0:
                self.em_dano = False

        # Atualiza duração da ação vertical (pulo/abaixar)
        if self.timer_acao_vertical > 0:
            self.timer_acao_vertical -= dt
            if self.timer_acao_vertical <= 0:
                self.abaixado = False
                self.pulando = False

        # Determina a animação correspondente ao estado
        if self.em_queda:
            anim_desejada = "queda"
        elif self.em_dano:
            anim_desejada = "dano"
        elif self.soco_timer > 0:
            anim_desejada = "soco_alto" if self.tipo_soco == "alto" else "soco_meio"
        elif self.pulando:
            anim_desejada = "pulo"
        elif self.abaixado:
            anim_desejada = "agachar"
        elif self.posicao == 1:
            anim_desejada = "esquiva_direita"
        elif self.posicao == -1:
            anim_desejada = "esquiva_esquerda"
        else:
            anim_desejada = "guarda"

        self.definir_animacao(anim_desejada)

        # Atualiza a animação ativa
        if self.animacao_atual in self.animacoes:
            self.animacoes[self.animacao_atual].atualizar(dt)

    def obter_frame_atual(self):
        """Retorna a superfície do frame atual da animação respeitando o flash de dano."""
        if self.animacao_atual in self.animacoes:
            flash = (self.timer_flash > 0)
            return self.animacoes[self.animacao_atual].obter_frame(flash=flash)
        return None
