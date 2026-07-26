import hashlib
import uuid
# Generate pseudo-random coefficients for polynomial of degree t-1
# coeffs[0] = secret

#Shamir Secret Sharing 

# We operate over the prime field defined by the order of the NIST P-256 curve.
# Reference value from standards (secp256r1 order):

SECP256R1_ORDER = int(
    "FFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551", 16
)


def _poly_eval(coeffs, x, p):
    """Evaluate polynomial with coefficients coeffs at x modulo p.
    coeffs[0] is constant term (secret), Horner's method used.
    """
    res = 0
    for c in reversed(coeffs):
        res = (res * x + c) % p
    return res


def sss_split(secret: int, n: int, t: int, p: int = SECP256R1_ORDER):
    #Split a secret into n shares with threshold t using Shamir's Secret Sharing.
    #secret: integer in [1, p-1]
    #n: number of shares to generate
    #t: reconstruction threshold (2 <= t <= n)
    #p: prime modulus (default: secp256r1 order)
    #returns list of shares 

    if not (1 < t <= n):
        raise ValueError("threshold t must satisfy 1 < t <= n")
    if not (0 < secret < p):
        raise ValueError("secret must be in field range")

    # Generate pseudo-random coefficients for polynomial of degree t-1
    # coeffs[0] = secret

    seed = uuid.uuid4().bytes
    coeffs = [secret]
    for i in range(1, t):
        h = hashlib.sha256(seed + i.to_bytes(2, "big")).digest()
        ai = int.from_bytes(h, "big") % p
        if ai == 0:
            ai = 1
        coeffs.append(ai)

    shares = []
    for x in range(1, n + 1):
        y = _poly_eval(coeffs, x, p)
        shares.append((x, y))
    return shares


def _lagrange_interpolate(x_values, y_values, p):
    #Lagrange interpolation at x=0 to recover the secret.
    #x_values: list of x coordinates of shares
    #y_values: list of y values of shares
    #p: prime modulus
    #Returns the reconstructed secret (integer modulo p)
    k = len(x_values)
    if k != len(y_values):
        raise ValueError("x_values and y_values length mismatch")
    secret = 0
    for i in range(k):
        xi, yi = x_values[i], y_values[i]
        num, den = 1, 1
        for j in range(k):
            if i == j:
                continue
            xj = x_values[j]
            num = (num * (-xj)) % p
            den = (den * (xi - xj)) % p
        inv_den = pow(den % p, -1, p)
        li = (num * inv_den) % p
        secret = (secret + yi * li) % p
    return secret


def sss_reconstruct(shares, p: int = SECP256R1_ORDER) -> int:
    #Reconstruct the secret from a list of shares.
    #shares: list of (x, y) tuples
    #p: prime modulus
    #Returns the reconstructed secret as an integer.
    x_values = [x for x, _ in shares]
    y_values = [y for _, y in shares]
    return _lagrange_interpolate(x_values, y_values, p)
