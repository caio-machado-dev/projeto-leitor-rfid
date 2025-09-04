import socket
import threading
import sqlite3
import datetime
import time

class RFIDAccessControl:
    def __init__(self, host='127.0.0.1', port=5555):
        self.host = host
        self.port = port
        self.server_socket = None
        self.init_database()
        
    def init_database(self):
        """Inicializa o banco de dados SQLite com usuários autorizados"""
        self.conn = sqlite3.connect('access_control.db', check_same_thread=False)
        self.cursor = self.conn.cursor()
        
        # Cria tabela de usuários autorizados
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS authorized_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rfid_uid TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                department TEXT,
                access_level INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Cria tabela de logs de acesso
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS access_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rfid_uid TEXT NOT NULL,
                name TEXT,
                access_granted BOOLEAN,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                location TEXT DEFAULT 'Datacenter Main Door'
            )
        ''')
        
        # Insere usuários de exemplo se não existirem
        sample_users = [
            ('A1B2C3D4', 'João Silva', 'TI', 3),
            ('E5F6G7H8', 'Maria Santos', 'Administração', 2),
            ('I9J0K1L2', 'Pedro Costa', 'TI', 3),
            ('M3N4O5P6', 'Ana Oliveira', 'Segurança', 5),
            ('Q7R8S9T0', 'Carlos Lima', 'TI', 1)
        ]
        
        for uid, name, dept, level in sample_users:
            try:
                self.cursor.execute(
                    'INSERT INTO authorized_users (rfid_uid, name, department, access_level) VALUES (?, ?, ?, ?)',
                    (uid, name, dept, level)
                )
            except sqlite3.IntegrityError:
                pass  # Usuário já existe
        
        self.conn.commit()
        print("[DATABASE] Banco de dados inicializado com usuários de exemplo")
    
    def check_access(self, rfid_uid):
        """Verifica se o cartão RFID tem autorização de acesso"""
        self.cursor.execute(
            'SELECT name, department, access_level FROM authorized_users WHERE rfid_uid = ?',
            (rfid_uid,)
        )
        result = self.cursor.fetchone()
        
        if result:
            name, department, access_level = result
            return True, {
                'name': name,
                'department': department,
                'access_level': access_level
            }
        return False, None
    
    def log_access_attempt(self, rfid_uid, user_info, access_granted):
        """Registra tentativa de acesso no log"""
        name = user_info['name'] if user_info else 'Desconhecido'
        self.cursor.execute(
            'INSERT INTO access_logs (rfid_uid, name, access_granted) VALUES (?, ?, ?)',
            (rfid_uid, name, access_granted)
        )
        self.conn.commit()
    
    def simulate_door_control(self, access_granted, user_info=None):
        """Simula controle da trava eletrônica e feedback"""
        if access_granted:
            print("🟢 [TRAVA] Solenoide ATIVADO - Porta DESBLOQUEADA")
            print("🔊 [BUZZER] Beep de confirmação")
            print("💚 [LED VERDE] Acesso autorizado")
            if user_info:
                print(f"👤 [USUÁRIO] {user_info['name']} - {user_info['department']}")
                print(f"🔑 [NÍVEL] Acesso nível {user_info['access_level']}")
            
            # Simula timeout da trava (5 segundos)
            print("⏰ [SISTEMA] Porta permanecerá aberta por 5 segundos...")
            time.sleep(2)  # Simulação reduzida para 2s
            print("🔒 [TRAVA] Solenoide DESATIVADO - Porta BLOQUEADA")
        else:
            print("🔴 [TRAVA] Porta permanece BLOQUEADA")
            print("🔊 [BUZZER] Beep de erro (3x)")
            print("❤️ [LED VERMELHO] Acesso negado")
            print("⚠️ [ALERTA] Tentativa de acesso não autorizado")
    
    def handle_rfid_reader(self, client_socket, reader_location):
        """Gerencia comunicação com leitor RFID simulado"""
        print(f"[LEITOR CONECTADO] {reader_location}")
        
        while True:
            try:
                # Recebe UID do cartão RFID
                rfid_uid = client_socket.recv(1024).decode('utf-8').strip()
                
                if not rfid_uid or rfid_uid.lower() == 'sair':
                    print(f"[LEITOR DESCONECTADO] {reader_location}")
                    break
                
                timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                print(f"\n[{timestamp}] CARTÃO DETECTADO: {rfid_uid}")
                print(f"[LEITOR] {reader_location}")
                
                # Verifica autorização
                access_granted, user_info = self.check_access(rfid_uid)
                
                # Registra tentativa no log
                self.log_access_attempt(rfid_uid, user_info, access_granted)
                
                # Simula controle da porta
                self.simulate_door_control(access_granted, user_info)
                
                # Resposta para o leitor RFID
                if access_granted:
                    response = f"ACESSO_AUTORIZADO|{user_info['name']}|{user_info['department']}"
                else:
                    response = "ACESSO_NEGADO|Cartão não autorizado"
                
                client_socket.send(response.encode('utf-8'))
                print("-" * 60)
                
            except ConnectionResetError:
                print(f"[ERRO] Conexão perdida com {reader_location}")
                break
            except Exception as e:
                print(f"[ERRO] {reader_location}: {e}")
                break
        
        client_socket.close()
    
    def start_server(self):
        """Inicia o servidor de controle de acesso"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen()
            print("🏢 [SISTEMA RFID] Controle de Acesso Datacenter INICIADO")
            print(f"🌐 [SERVIDOR] Aguardando leitores RFID em {self.host}:{self.port}")
            print("🗄️ [DATABASE] SQLite conectado - access_control.db")
            print("=" * 60)
            
            while True:
                client_socket, client_address = self.server_socket.accept()
                
                # Recebe identificação do leitor
                reader_location = client_socket.recv(1024).decode('utf-8')
                
                # Cria thread para gerenciar o leitor RFID
                thread = threading.Thread(
                    target=self.handle_rfid_reader,
                    args=(client_socket, reader_location),
                    name=f"Thread-{reader_location}"
                )
                thread.daemon = True
                thread.start()
                
                print(f"[LEITORES ATIVOS] {threading.active_count() - 1}")
                
        except KeyboardInterrupt:
            print("\n[SISTEMA] Encerrando controle de acesso...")
        except Exception as e:
            print(f"[ERRO SISTEMA] {e}")
        finally:
            self.stop_server()
    
    def stop_server(self):
        """Para o servidor e fecha conexões"""
        if self.server_socket:
            self.server_socket.close()
        if hasattr(self, 'conn'):
            self.conn.close()
        print("[SISTEMA] Sistema de controle de acesso encerrado.")

if __name__ == "__main__":
    rfid_system = RFIDAccessControl()
    rfid_system.start_server()