# extrato, saldo, deposito, saque
# BASEADO NAS FUNÇÕES MAIN.PY

from abc import ABC, abstractmethod
from datetime import datetime


class Conta(ABC):

    def __init__(self, numero, cliente, saldo=0.0, transacoes=None):
        self.numero = str(numero)
        self.cliente = cliente
        self.saldo = float(saldo)
        self.transacoes = transacoes if transacoes is not None else []

    @property
    @abstractmethod
    def tipo(self):
        pass

    @abstractmethod
    def sacar(self, valor):
        pass

    def _registrar(self, descricao, valor):
        # valor positivo = entrada, negativo = saída
        self.transacoes.append({
            "data": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "descricao": descricao,
            "valor": valor,
            "saldo_apos": self.saldo
        })

    def depositar(self, valor, descricao="Depósito"):
        valor = float(valor)

        if valor > 0:
            self.saldo += valor
            self._registrar(descricao, valor)
            return True

        return False

    def transferir(self, conta_destino, valor):
        valor = float(valor)

        if valor <= 0:
            return False

        if self.saldo >= valor:
            if conta_destino.depositar(
                valor, f"Transferência recebida da conta {self.numero}"
            ):
                self.saldo -= valor
                self._registrar(
                    f"Transferência enviada para a conta {conta_destino.numero}",
                    -valor
                )
                return True

        return False

    def to_dict(self):
        return {
            "numero": self.numero,
            "cpf_cliente": self.cliente.cpf,
            "tipo": self.tipo,
            "saldo": self.saldo,
            "transacoes": self.transacoes
        }


class ContaCorrente(Conta):

    @property
    def tipo(self):
        return "corrente"

    def sacar(self, valor):
        valor = float(valor)

        if valor > 0 and self.saldo >= valor:
            self.saldo -= valor
            self._registrar("Saque", -valor)
            return True

        return False


class ContaPoupanca(Conta):

    @property
    def tipo(self):
        return "poupanca"

    def sacar(self, valor):
        valor = float(valor)

        if valor > 0 and self.saldo >= valor:
            self.saldo -= valor
            self._registrar("Saque", -valor)
            return True

        return False

    def render_juros(self, taxa=0.005):
        if self.saldo > 0:
            rendimento = self.saldo * taxa
            self.saldo += rendimento
            self._registrar("Rendimento", rendimento)