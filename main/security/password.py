from pwdlib import PasswordHash

passwordHasher = PasswordHash.recommended()

def hashPassword(password: str) -> str:
    return passwordHasher.hash(password)

def verifyPassword(password: str, hashedPassword: str) -> bool:
    return passwordHasher.verify(password, hashedPassword)