"""Static cross-section of two tangent islands and a circular flex hinge, in mm."""

from dataclasses import dataclass
from itertools import combinations
from math import atan2, cos, degrees, isfinite, pi, sin


@dataclass(frozen=True)
class Board:
    processor: float = 18.0
    radio: float = 16.5
    hinge: float = 8.5
    flex: float = 0.12
    backing: float = 0.40
    parts: float = 2.80


def circles(points):
    """Possible minimum enclosing circles of a finite set, using complex XY."""
    for p, q in combinations(points, 2):
        yield (p + q) / 2, abs(p - q) / 2
    for p, q, r in combinations(points, 3):
        # Translate and scale the three points to 0, 1, z.
        z = (r - p) / (q - p)
        if abs(z.imag) > 1e-12:
            offset = (q - p) * complex(0.5, (abs(z) ** 2 - z.real) / (2 * z.imag))
            yield p + offset, abs(offset)


def enclose(vertices, inner, outer, half):
    """Bound the continuous region from below and above to 1e-8 mm."""
    points = set(vertices)
    for _ in range(32):
        centre, radius = min(
            (
                (c, r)
                for c, r in circles(sorted(points, key=lambda p: (p.real, p.imag)))
                if all(abs(p - c) <= r + 1e-10 for p in points)
            ),
            key=lambda item: item[1],
        )
        # Arc endpoints already belong to the finite set. Interior maxima
        # lie directly opposite the centre, on either boundary arc.
        angle = atan2(-centre.real, -centre.imag)
        if abs(angle) <= half:
            points.update(complex(sin(angle), cos(angle)) * r for r in (inner, outer))
        bound = max(abs(p - centre) for p in points)
        if bound - radius <= 1e-8:
            return centre, bound
    raise ArithmeticError("Circle bounds did not converge")


def section(board, inner, lead):
    if not all(isfinite(value) for value in (*vars(board).values(), inner, lead)):
        raise ValueError("Dimensions must be finite")
    if min(board.processor, board.radio, board.flex, inner, lead) <= 0:
        raise ValueError("Lengths must be positive")
    if min(board.backing, board.parts) < 0:
        raise ValueError("Negative thickness")
    half = (board.hinge - 2 * lead) / (2 * inner + board.flex)
    if not 0 < half <= pi / 2:
        raise ValueError("Model requires a turn between 0 and 180 degrees")
    outer = inner + board.flex
    # At a half turn cos(pi/2) would invent a positive gap at contact.
    c = 0.0 if half == pi / 2 else cos(half)
    vertices = []
    tips = []
    for side, width in ((-1, board.processor), (1, board.radio)):
        normal = complex(side * sin(half), c)
        tangent = complex(side * c, -sin(half))
        # Lead rectangle, then full-width island including parts and backing.
        for start, stop, low, high in (
            (0, lead, inner, outer),
            (lead, lead + width, inner - board.parts, outer + board.backing),
        ):
            corners = [
                normal * r + tangent * s for s in (start, stop) for r in (low, high)
            ]
            if min(side * p.real for p in corners) <= 0:
                raise ValueError("Opposite envelopes touch or cross centre plane")
            vertices.extend(corners)
        tips.append(corners[-2:])
    centre, radius = enclose(vertices, inner, outer, half)
    gap = 2 * ((inner - board.parts) * sin(half) + lead * c)
    return degrees(2 * half), centre, radius, gap, tips


def xy(point):
    return f"({point.real:.3f}, {point.imag:.3f})"


if __name__ == "__main__":
    board = Board()
    for bore, inner, lead in ((24.8, 3.0, 0.5), (41.6, 8.0, 1.0)):
        turn, centre, radius, gap, tips = section(board, inner, lead)
        margin = bore / 2 - radius
        print(f"ID {bore}, inside R{inner}, lead {lead}, turn {turn:.3f} deg")
        print(f"  centre {xy(centre)}, minimum ID {2 * radius:.4f}")
        print(f"  radial margin {margin:.4f}, parts gap {gap:.4f}")
        for name, (front, back) in zip(("processor", "radio"), tips):
            print(f"  {name} free edge, part {xy(front)}, backing {xy(back)}")
        if margin <= 0 or inner < max(3.0, 15 * board.flex):
            raise SystemExit("Fails nominal fit or inside radius criterion")
