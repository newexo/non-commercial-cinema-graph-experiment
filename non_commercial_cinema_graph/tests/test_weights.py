import math

import networkx as nx
import pytest
from art_graph.cinegraph import fame
from art_graph.cinegraph.node_types import PersonNode, WorkNode

from .. import imdb_tsv, weights
from .tsv_rows import VOTES_MEAN, VOTES_STD, make_graph

ADA, BEA, DEE = PersonNode(1), PersonNode(2), PersonNode(4)
FIRST, SECOND, FOURTH = WorkNode(101), WorkNode(102), WorkNode(104)


@pytest.fixture
def multi_weight_graph():
    g = nx.cycle_graph(3)
    g.edges[(0, 1)].update({"a": 0, "b": 1})
    g.edges[(1, 2)].update({"a": 3, "b": 2})
    g.edges[(2, 0)].update({"a": 1, "b": -1})
    return g


def test_credit_order_weight():
    assert weights.credit_order_weight(1) == pytest.approx(1)
    assert weights.credit_order_weight(3) == pytest.approx(0.4172170546520899)
    assert weights.credit_order_weight(5) == pytest.approx(0.12993833825732815)
    assert weights.credit_order_weight(10) == pytest.approx(0.004945246313269536)


def test_rating_weight():
    assert weights.rating_weight(10) == 1
    assert weights.rating_weight(7.5) == 0.75
    assert weights.rating_weight(2.5) == 0.25


def test_normalized_activation():
    assert weights.normalized_activation(-2) == pytest.approx(0.01798620996209155)
    assert weights.normalized_activation(-1) == pytest.approx(0.11920292202211757)
    assert weights.normalized_activation(0) == pytest.approx(0.5)
    assert weights.normalized_activation(1) == pytest.approx(0.8807970779778824)
    assert weights.normalized_activation(2) == pytest.approx(0.9820137900379085)


def test_node_mean_std():
    g = make_graph()
    mu, sigma = weights.node_mean_std(
        g, imdb_tsv.get_votes, lambda n, _: not n.is_person
    )
    assert mu == pytest.approx(VOTES_MEAN)
    assert sigma == pytest.approx(VOTES_STD)


def test_votes_mean_std():
    mu, sigma = weights.votes_mean_std(make_graph())
    assert mu == pytest.approx(VOTES_MEAN)
    assert sigma == pytest.approx(VOTES_STD)


def test_multiply_weights(multi_weight_graph):
    g = multi_weight_graph
    assert weights.multiply_weights(g, "a", "b") == "a_b"
    assert [g.edges[e]["a_b"] for e in [(0, 1), (1, 2), (2, 0)]] == [0, 6, -1]


def test_sum_weights(multi_weight_graph):
    g = multi_weight_graph
    assert weights.sum_weights(g, "a", "b", new_weight="total") == "total"
    assert [g.edges[e]["total"] for e in [(0, 1), (1, 2), (2, 0)]] == [1, 5, 0]


def test_weight_by_normalized_votes():
    def activate(votes):
        return (math.tanh((votes - VOTES_MEAN) / VOTES_STD) + 1) / 2

    g = make_graph()
    weights.weight_by_normalized_votes(g, weight="vote_weight")
    assert g.edges[(ADA, FIRST)]["vote_weight"] == pytest.approx(activate(1000))
    assert g.edges[(ADA, SECOND)]["vote_weight"] == pytest.approx(activate(3000))
    assert g.edges[(BEA, FOURTH)]["vote_weight"] == pytest.approx(activate(7000))
    assert g.edges[(DEE, FIRST)]["vote_weight"] == pytest.approx(activate(1000))


def test_weight_only_actors():
    g = make_graph()
    weights.weight_only_actors(g, weight="actor_weight")
    assert g.edges[(ADA, FIRST)]["actor_weight"] == 1
    assert g.edges[(ADA, SECOND)]["actor_weight"] == 1
    assert g.edges[(BEA, FOURTH)]["actor_weight"] == 1
    assert g.edges[(DEE, FIRST)]["actor_weight"] == 0


def test_weight_credit_order():
    def activation(order):
        return math.tanh((1 - order) / 3) + 1

    g = make_graph()
    weights.weight_credit_order(g, weight="credit_weight")
    assert g.edges[(ADA, FIRST)]["credit_weight"] == activation(1)
    assert g.edges[(ADA, SECOND)]["credit_weight"] == activation(2)
    assert g.edges[(BEA, FOURTH)]["credit_weight"] == activation(3)
    assert g.edges[(DEE, FIRST)]["credit_weight"] == activation(5)


def test_weight_by_rating():
    g = make_graph()
    weights.weight_by_rating(g, weight="rating_weight")
    assert g.edges[(ADA, FIRST)]["rating_weight"] == pytest.approx(0.69)
    assert g.edges[(ADA, SECOND)]["rating_weight"] == pytest.approx(0.70)
    assert g.edges[(BEA, FOURTH)]["rating_weight"] == pytest.approx(0.66)
    assert g.edges[(DEE, FIRST)]["rating_weight"] == pytest.approx(0.69)


def test_weight_by_rating_with_a_missing_rating():
    g = make_graph()
    del g.nodes[FIRST]["rating"]
    weights.weight_by_rating(g, weight="rating_weight")
    assert g.edges[(ADA, FIRST)]["rating_weight"] == 0
    assert g.edges[(ADA, SECOND)]["rating_weight"] == pytest.approx(0.70)
    assert g.edges[(DEE, FIRST)]["rating_weight"] == 0


def credit(g, person, work, ordering, category="actor"):
    imdb_tsv.add_contribution(
        g,
        {
            "tconst": f"tt{work.id:07d}",
            "ordering": ordering,
            "nconst": f"nm{person.id:07d}",
            "category": category,
            "job": "\\N",
        },
    )


def test_weight_by_murdock_billing_follows_billing_among_actors():
    g = make_graph()
    credit(g, BEA, FIRST, 3, category="actress")
    weights.weight_by_murdock_billing(g)
    x = fame.normalized_exponential_decay(2)
    assert g.edges[(ADA, FIRST)]["weight"] == pytest.approx(x[0])
    assert g.edges[(BEA, FIRST)]["weight"] == pytest.approx(x[1])
    assert g.edges[(DEE, FIRST)]["weight"] == 0
    assert g.edges[(ADA, SECOND)]["weight"] == pytest.approx(1)


def test_weight_by_murdock_billing_does_not_cap_the_billing():
    g = make_graph()
    credit(g, ADA, FOURTH, 12)
    credit(g, DEE, FOURTH, 11)
    weights.weight_by_murdock_billing(g)
    x = fame.normalized_exponential_decay(3)
    assert g.edges[(BEA, FOURTH)]["weight"] == pytest.approx(x[0])
    assert g.edges[(DEE, FOURTH)]["weight"] == pytest.approx(x[1])
    assert g.edges[(ADA, FOURTH)]["weight"] == pytest.approx(x[2])


def test_weight_by_murdock_billing_takes_an_exponent_and_a_weight_name():
    g = make_graph()
    credit(g, BEA, FIRST, 3, category="actress")
    weights.weight_by_murdock_billing(g, exponent=-2.0, weight="billing")
    x = fame.normalized_exponential_decay(2, exponent=-2.0)
    assert g.edges[(ADA, FIRST)]["billing"] == pytest.approx(x[0])
    assert g.edges[(BEA, FIRST)]["billing"] == pytest.approx(x[1])
    assert "weight" not in g.edges[(ADA, FIRST)]


def test_weight_by_murdock_billing_refuses_an_edge_without_billing():
    g = make_graph()
    del g.edges[(ADA, FIRST)]["ordering"]
    with pytest.raises(KeyError):
        weights.weight_by_murdock_billing(g)
