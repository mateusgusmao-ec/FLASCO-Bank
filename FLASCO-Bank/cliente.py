# Funções que dizem respeito ao cadastro do cliente
# Login do cliente
# BASEADO NAS FUNÇÕES MAIN.PY

class Cliente:
    def __init__(self, nome, cpf, data_nascimento):
        self.nome = nome
        self.cpf = self.limpar_cpf(cpf)
        self.data_nascimento = str(data_nascimento)
        self.contas = []

    def adicionar_conta(self, conta):
        if conta not in self.contas:
            self.contas.append(conta)

    def to_dict(self):
        return {
            "nome": self.nome,
            "cpf": self.cpf,
            "data_nascimento": self.data_nascimento
        }

    @classmethod
    def from_dict(cls, dados):
        return cls(
            nome=dados["nome"],
            cpf=dados["cpf"],
            data_nascimento=dados["data_nascimento"]
        )

    @staticmethod
    def limpar_cpf(cpf):
        cpf_texto = str(cpf).strip()
        cpf_numeros = ""

        for letra in cpf_texto:
            if letra.isdigit():
                cpf_numeros += letra

        return cpf_numeros

    @staticmethod
    def validar_cpf(cpf):
        cpf = Cliente.limpar_cpf(cpf)

        if len(cpf) != 11:
            return False

        if cpf == cpf[0] * 11:
            return False

        soma = 0

        for i in range(9):
            soma += int(cpf[i]) * (10 - i)

        primeiro_digito = (soma * 10) % 11

        if primeiro_digito == 10:
            primeiro_digito = 0

        if primeiro_digito != int(cpf[9]):
            return False

        soma = 0

        for i in range(10):
            soma += int(cpf[i]) * (11 - i)

        segundo_digito = (soma * 10) % 11

        if segundo_digito == 10:
            segundo_digito = 0

        if segundo_digito != int(cpf[10]):
            return False

        return True
