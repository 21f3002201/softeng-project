# This is a utility script to hash passwords (Only for Development)

from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()


def get_password_hash(password: str):
    return password_hash.hash(password)


def verify_password(password: str, hash: str):
    return password_hash.verify(password, hash)


input_password = input("Enter a password: ")
hashed_password = get_password_hash(input_password)
print(f"Password hash: {hashed_password}")
print("Verify password:")
input_verification = input("Enter the password: ")
print(verify_password(input_verification, hashed_password))

# Enter a password: asdf
# Password hash: $argon2id$v=19$m=65536,t=3,p=4$MQDrAGNa34Osw8GphGIjbg$+I34rPmObhrZO71SutTmZwgClc9ND25YHV78++qobKo
# Verify password:
# Enter the password: asdf
# True
