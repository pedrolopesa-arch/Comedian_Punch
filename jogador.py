# Lógica e estado do jogador

class Jogador:
    def __init__(self):
        self.vida = 100
        self.posicao = 0  # -1 esquerda, 0 centro, 1 direita
        self.cooldown = 0.0
        self.soco_timer = 0.0
        self.timer_flash = 0.0
        self.abaixado = False
        self.pulando = False

    def levar_dano(self, valor):
        self.vida = max(0, self.vida - valor)
        self.timer_flash = 0.15  # Ativa o flash branco de dano

    def socar(self, inimigo):
        if self.cooldown > 0:
            return
        self.soco_timer = 0.15
        if inimigo.estado == "recuperacao":
            inimigo.levar_dano(8)
            self.cooldown = 0.35
        else:
            self.cooldown = 0.9  # soco no ar: castigo maior

    def atualizar(self, dt):
        self.cooldown = max(0.0, self.cooldown - dt)
        self.soco_timer = max(0.0, self.soco_timer - dt)
        self.timer_flash = max(0.0, self.timer_flash - dt)
