from audio import audio

# Lógica e estado do jogador com esquivas completas e efeitos sonoros sintetizados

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

    def levar_dano(self, valor):
        """Aplica dano ao jogador, aciona flash branco e som de dano."""
        self.vida = max(0, self.vida - valor)
        self.timer_flash = 0.15
        audio.tocar_som("dano_jogador")

    def socar(self, inimigo):
        """Desfere um soco contra o oponente."""
        if self.cooldown > 0 or self.abaixado or self.pulando:
            return
        self.soco_timer = 0.15
        if inimigo.estado == "recuperacao":
            inimigo.levar_dano(8)
            audio.tocar_som("soco_acerto")
            self.cooldown = 0.35
        else:
            audio.tocar_som("soco_ar")
            self.cooldown = 0.85  # soco no ar: castigo maior

    def travar_soco(self, segundos):
        """Trava o soco do jogador por uma penalidade (ex: responder cedo demais no taunt)."""
        self.cooldown = max(self.cooldown, segundos)

    def pular(self):
        """Executa um pulo para desviar de golpes baixos."""
        if self.cooldown_vertical <= 0 and not self.abaixado and self.soco_timer <= 0:
            self.pulando = True
            self.abaixado = False
            self.timer_acao_vertical = 0.40
            self.cooldown_vertical = 0.55

    def abaixar(self):
        """Abaixa para desviar de socos altos."""
        if self.cooldown_vertical <= 0 and not self.pulando and self.soco_timer <= 0:
            self.abaixado = True
            self.pulando = False
            self.timer_acao_vertical = 0.40
            self.cooldown_vertical = 0.55

    def atualizar(self, dt):
        """Atualiza os temporizadores de cooldowns e ações do jogador."""
        self.cooldown = max(0.0, self.cooldown - dt)
        self.soco_timer = max(0.0, self.soco_timer - dt)
        self.timer_flash = max(0.0, self.timer_flash - dt)
        self.cooldown_vertical = max(0.0, self.cooldown_vertical - dt)

        # Atualiza duração da ação vertical (pulo/abaixar)
        if self.timer_acao_vertical > 0:
            self.timer_acao_vertical -= dt
            if self.timer_acao_vertical <= 0:
                self.abaixado = False
                self.pulando = False
