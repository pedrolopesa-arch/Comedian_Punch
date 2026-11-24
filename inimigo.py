import random

# Lógica e estado dos lutadores adversários

class Inimigo:
    def __init__(self, dados):
        self.dados = dados
        self.vida_max = dados["vida"]
        self.vida = self.vida_max
        self.estado = "espera"  # espera -> aviso -> ataque -> recuperacao
        self.tempo = dados["espera"]
        self.lado = 0
        self.timer_flash = 0.0

    def levar_dano(self, valor):
        """Aplica dano ao inimigo e aciona o flash branco."""
        self.vida = max(0, self.vida - valor)
        self.timer_flash = 0.15

    def atualizar(self, dt, jogador):
        self.tempo -= dt
        self.timer_flash = max(0.0, self.timer_flash - dt)

        if self.tempo > 0:
            return
        if self.estado == "espera":
            self.estado = "aviso"
            self.lado = random.choice([-1, 1])
            self.tempo = self.dados["aviso"]
        elif self.estado == "aviso":
            self.estado = "ataque"
            self.tempo = 0.25
            # O jogador desvia indo para o lado oposto ao do golpe.
            if jogador.posicao != -self.lado:
                jogador.levar_dano(self.dados["dano"])
        elif self.estado == "ataque":
            self.estado = "recuperacao"
            self.tempo = 0.9
        elif self.estado == "recuperacao":
            self.estado = "espera"
            self.tempo = self.dados["espera"]
