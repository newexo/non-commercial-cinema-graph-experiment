"""The famous graph: the first two billed in well-rated, popular films."""

import networkx as nx
from sqlalchemy.orm import Session

from . import name_lookup, queries


def famous_graph(session: Session) -> nx.Graph:
    """Build the famous graph from the database ``session`` is bound to.

    Its nodes are art-graph ``PersonNode``s and ``WorkNode``s, with an edge
    from each person to each famous film they were billed first or second in.
    ``queries.famous_query`` says which films count as famous.
    """
    return queries.compute_graph(queries.famous_query(session))


def summarize(g: nx.Graph, session: Session, top: int = 10) -> dict:
    """Count the graph's people, films, edges and connected pieces.

    ``top_people`` lists the ``top`` people in the most films as
    ``(name, nconst, films)``, ties broken by name.
    """
    people = [n for n in g if n.is_person]
    pieces = [len(c) for c in nx.connected_components(g)]
    ranked = sorted(
        ((name_lookup.node_lookup(session, p), p.id, g.degree(p)) for p in people),
        key=lambda row: (-row[2], row[0]),
    )
    return {
        "people": len(people),
        "films": g.number_of_nodes() - len(people),
        "edges": g.number_of_edges(),
        "components": len(pieces),
        "largest_component": max(pieces, default=0),
        "top_people": ranked[:top],
    }


def format_summary(summary: dict) -> str:
    """Render a ``summarize`` result as lines of text."""
    nodes = summary["people"] + summary["films"]
    share = summary["largest_component"] / nodes if nodes else 0
    lines = [
        f"{summary['people']:,} people, {summary['films']:,} films, "
        f"{summary['edges']:,} edges",
        f"{summary['components']:,} connected pieces; the largest has "
        f"{summary['largest_component']:,} of {nodes:,} nodes ({share:.1%})",
        "people with the most films:",
    ]
    lines += [
        f"  {films:4}  {name} (nm{nconst:07})"
        for name, nconst, films in summary["top_people"]
    ]
    return "\n".join(lines)
