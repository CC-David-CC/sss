"""Keep the October screen and its 66-skill pack fixed as the live catalog grows."""

from .records import digest

SKILLS = tuple("""
math.place_value math.add.no_carry math.add.carry math.multiply math.divide
math.fraction math.ratio math.units math.add.signed state.registers math.dot
math.matrix_product logic.and logic.or logic.not logic.deduction math.area
math.volume logic.xor math.subtract.no_borrow math.subtract.borrow math.subtract.signed
math.remainder math.probability logic.proof logic.joint_premises logic.premise_robustness
logic.reverse_support math.absolute math.bayes math.equal math.greater math.ceil
math.decimal.add math.decimal.divide math.decimal.multiply math.decimal.subtract
math.power math.polynomial_value math.polynomial_derivative math.definite_integral
math.determinant math.linear_equation math.quadratic_roots math.eigenvalues
math.less math.floor math.fraction.add math.fraction.compare math.fraction.divide
math.fraction.multiply math.fraction.subtract math.linear_system math.maximum
math.mean math.median math.method_selection math.minimum math.percent.of
math.percent.change math.percent.reverse math.perimeter math.quadratic_minimum
math.round math.triangle_area math.variance
""".split())


def snapshot(graph):
    keys = [k for k in graph.order if k in SKILLS and graph.nodes[k]["status"] == "implemented"]
    if digest(keys) != "e9e77e21b8cf1bed510f0b046d35af7779cc8876da6a85bc89868e449a30d5e1":
        raise ValueError("Requalify changed Mixed66 membership or order")
    return keys
