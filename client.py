import socket
import random
import time

class RFIDCardSimulator:
    def __init__(self):
        # UIDs de cartões para simulação
        self.authorized_cards = [
            "A1B2C3D4",  # João Silva - TI
            "E5F6G7H8",  # Maria Santos - Administração  
            "I9J0K1L2",  # Pedro Costa - TI
            "M3N4O5P6",  # Ana Oliveira - Segurança
            "Q7R8S9T0"   # Carlos Lima - TI
        ]
        
        self.unauthorized_cards = [
            "X1Y2Z3A4",  # Cartão não cadastrado
            "B5C6D7E8",  # Cartão inválido
            "F9G0H1I2",  # Cartão expirado
        ]
        
        # Localização do leitor RFID
        self.reader_location = "Leitor_Datacenter_Principal"
        
    def connect_to_server(self):
        """Conecta ao servidor de controle de acesso"""
        try:
            self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client.connect(('127.0.0.1', 5555))
            
            # Envia identificação do leitor
            self.client.send(self.reader_location.encode('utf-8'))
            print(f"🔌 [CONECTADO] {self.reader_location}")
            return True
        except Exception as e:
            print(f"❌ [ERRO CONEXÃO] {e}")
            return False
    
    def simulate_card_reading(self):
        """Simula a leitura de diferentes cartões RFID"""
        print("\n📱 [SIMULADOR RFID] Sistema iniciado")
        print("🎯 [INSTRUÇÕES]:")
        print("   1 - Cartão autorizado aleatório")
        print("   2 - Cartão não autorizado aleatório") 
        print("   3 - Cartão específico (digite UID)")
        print("   4 - Simulação automática contínua")
        print("   'sair' - Encerrar simulador")
        print("-" * 50)
        
        try:
            while True:
                print("\n💳 [AGUARDANDO] Aproxime um cartão do leitor...")
                choice = input("Escolha uma opção (1-4) ou 'sair': ").strip()
                
                if choice.lower() == 'sair':
                    self.client.send("sair".encode('utf-8'))
                    break
                elif choice == '1':
                    # Cartão autorizado
                    card_uid = random.choice(self.authorized_cards)
                    self.process_card(card_uid, "autorizado")
                    
                elif choice == '2':
                    # Cartão não autorizado
                    card_uid = random.choice(self.unauthorized_cards)
                    self.process_card(card_uid, "não autorizado")
                    
                elif choice == '3':
                    # Cartão específico
                    card_uid = input("Digite o UID do cartão (ex: A1B2C3D4): ").strip().upper()
                    if card_uid:
                        self.process_card(card_uid, "específico")
                    else:
                        print("❌ UID inválido!")
                        
                elif choice == '4':
                    # Simulação automática
                    print("🔄 [MODO AUTOMÁTICO] Simulando leituras a cada 3 segundos...")
                    print("    Pressione Ctrl+C para parar")
                    self.automatic_simulation()
                    
                else:
                    print("❌ Opção inválida!")
                    
        except KeyboardInterrupt:
            print("\n⏹️ [SIMULADOR] Parando simulação...")
            try:
                self.client.send("sair".encode('utf-8'))
            except:
                pass
        finally:
            self.client.close()
            print("🔌 [DESCONECTADO] Simulador encerrado")
    
    def process_card(self, card_uid, card_type):
        """Processa a leitura de um cartão específico"""
        print(f"\n📡 [LENDO CARTÃO] UID: {card_uid} ({card_type})")
        
        # Simula tempo de leitura do RFID
        print("⏳ Processando...")
        time.sleep(0.5)
        
        try:
            # Envia UID para o servidor
            self.client.send(card_uid.encode('utf-8'))
            
            # Recebe resposta do servidor
            response = self.client.recv(1024).decode('utf-8')
            
            # Processa resposta
            if "ACESSO_AUTORIZADO" in response:
                parts = response.split('|')
                if len(parts) >= 3:
                    name = parts[1]
                    department = parts[2]
                    print(f"✅ [ACESSO LIBERADO] {name} - {department}")
                else:
                    print("✅ [ACESSO LIBERADO]")
            else:
                print("❌ [ACESSO NEGADO] Cartão não autorizado")
                
            time.sleep(1)  # Pausa para visualizar resultado
            
        except Exception as e:
            print(f"❌ [ERRO] {e}")
    
    def automatic_simulation(self):
        """Simulação automática de cartões"""
        try:
            counter = 1
            while True:
                print(f"\n🔄 [SIMULAÇÃO {counter}]")
                
                # 70% chance de cartão autorizado, 30% não autorizado
                if random.random() < 0.7:
                    card_uid = random.choice(self.authorized_cards)
                    card_type = "autorizado"
                else:
                    card_uid = random.choice(self.unauthorized_cards)
                    card_type = "não autorizado"
                
                self.process_card(card_uid, card_type)
                counter += 1
                time.sleep(3)  # Intervalo entre leituras
                
        except KeyboardInterrupt:
            print("\n⏹️ [AUTOMÁTICO] Simulação automática interrompida")

def main():
    print("🏢 SIMULADOR DE CARTÃO RFID - DATACENTER")
    print("🔐 Sistema de Controle de Acesso")
    print("=" * 50)
    
    simulator = RFIDCardSimulator()
    
    if simulator.connect_to_server():
        simulator.simulate_card_reading()
    else:
        print("❌ Não foi possível conectar ao servidor")
        print("   Certifique-se de que o servidor está rodando")

if __name__ == "__main__":
    main()