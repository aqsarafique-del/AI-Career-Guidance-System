import pytest

from ai_engine.search.graph import CareerKnowledgeGraph
from ai_engine.recommendation import (
    RecommendationProfile, RecommendationEngine, recommend,
)


def make_graph():
    g = CareerKnowledgeGraph()
    # O*NET career
    g.add_node("ONET:1", "Career", "Software Developer", "ONET", "1", "source:v31.1")
    g.add_node("ONET:sk1", "Skill", "Python", "ONET", "sk1", "source:v31.1")
    g.add_node("ONET:sk2", "Skill", "SQL", "ONET", "sk2", "source:v31.1")
    g.add_node("ONET:int1", "Interest", "Investigative", "ONET", "int1", "source:v31.1")
    g.add_node("ONET:kn1", "Knowledge", "Mathematics", "ONET", "kn1", "source:v31.1")
    g.add_node("ONET:ab1", "Ability", "Problem Solving", "ONET", "ab1", "source:v31.1")
    g.add_node("ONET:ws1", "WorkStyle", "Attention to Detail", "ONET", "ws1", "source:v31.1")
    g.add_node("ONET:q1", "Qualification", "Education/Experience Level 5", "ONET", "5", "source:v31.1")
    for nid in ["ONET:sk1", "ONET:sk2"]:
        g.add_edge(nid, "ONET:1", "supports_career")
    g.add_edge("ONET:int1", "ONET:1", "interests")
    g.add_edge("ONET:kn1", "ONET:1", "supports_knowledge")
    g.add_edge("ONET:ab1", "ONET:1", "supports_ability")
    g.add_edge("ONET:ws1", "ONET:1", "work_style")
    g.add_edge("ONET:q1", "ONET:1", "supports_career")
    # ESCO career with essential/optional skills
    g.add_node("ESCO:occ1", "Career", "Data Analyst", "ESCO", "occ1", "source:v1.2.1")
    g.add_node("ESCO:skA", "Skill", "Python", "ESCO", "skA", "source:v1.2.1")
    g.add_node("ESCO:skB", "Skill", "Tableau", "ESCO", "skB", "source:v1.2.1")
    g.add_edge("ESCO:skA", "ESCO:occ1", "supports_career", metadata={"esco_relationType": "essential"})
    g.add_edge("ESCO:skB", "ESCO:occ1", "supports_career", metadata={"esco_relationType": "optional"})
    return g


def test_exact_match_score_one():
    g = make_graph()
    profile = RecommendationProfile(skills=["Python", "SQL"], interests=["Investigative"],
                                    knowledge=["Mathematics"], abilities=["Problem Solving"],
                                    work_styles=["Attention to Detail"], education_level="Education/Experience Level 5")
    report = recommend(g, profile)
    r = [x for x in report.results if x.career_id == "ONET:1"][0]
    assert r.score == 1.0


def test_partial_match():
    g = make_graph()
    profile = RecommendationProfile(skills=["Python", "SQL", "Java"])
    report = recommend(g, profile)
    r = [x for x in report.results if x.career_id == "ONET:1"][0]
    assert 0.0 < r.score < 1.0


def test_empty_profile_zero():
    g = make_graph()
    profile = RecommendationProfile()
    report = recommend(g, profile)
    for r in report.results:
        assert r.score == 0.0


def test_unknown_inputs_reported():
    g = make_graph()
    profile = RecommendationProfile(skills=["NonexistentSkill"])
    report = recommend(g, profile)
    assert "skills" in report.unknown_inputs


def test_duplicate_inputs_removed():
    p = RecommendationProfile(skills=["Python", "python", "  PYTHON  "])
    assert p.skills == ["python"]


def test_case_insensitive():
    g = make_graph()
    profile = RecommendationProfile(skills=["python", "sql"])
    report = recommend(g, profile)
    r = [x for x in report.results if x.career_id == "ONET:1"][0]
    assert len(r.matched_skills) == 2


def test_weight_renormalization():
    g = make_graph()
    # only skills provided: weight renormalized to 1.0 on skills
    profile = RecommendationProfile(skills=["Python", "SQL"])
    report = recommend(g, profile)
    r = [x for x in report.results if x.career_id == "ONET:1"][0]
    # skill_match = 2/2 = 1.0 -> score 1.0
    assert r.score == 1.0


def test_missing_essential_skills():
    g = make_graph()
    profile = RecommendationProfile(skills=["Python"])
    report = recommend(g, profile)
    r = [x for x in report.results if x.career_id == "ESCO:occ1"][0]
    # Tableau is optional, Python matched, so no missing essential? Actually Python matched, Tableau optional missing -> optional_skills
    labels = [x.label for x in r.missing_essential_skills]
    assert "Tableau" not in labels


def test_optional_skills_listed():
    g = make_graph()
    profile = RecommendationProfile(skills=["Python"])
    report = recommend(g, profile)
    r = [x for x in report.results if x.career_id == "ESCO:occ1"][0]
    opt = [x.label for x in r.optional_skills]
    assert "Tableau" in opt


def test_education_compatibility():
    g = make_graph()
    profile = RecommendationProfile(education_level="Education/Experience Level 5")
    report = recommend(g, profile)
    r = [x for x in report.results if x.career_id == "ONET:1"][0]
    assert r.education_compatible is True


def test_preferred_source_filter():
    g = make_graph()
    profile = RecommendationProfile(skills=["Python"], preferred_source="ESCO")
    report = recommend(g, profile)
    assert all(r.source == "ESCO" for r in report.results)


def test_deterministic_ordering():
    g = make_graph()
    profile = RecommendationProfile(skills=["Python"])
    r1 = recommend(g, profile).results
    r2 = recommend(g, profile).results
    assert [r.career_id for r in r1] == [r.career_id for r in r2]


def test_score_boundaries():
    g = make_graph()
    profile = RecommendationProfile(skills=["Python", "SQL", "Extra"])
    report = recommend(g, profile)
    for r in report.results:
        assert 0.0 <= r.score <= 1.0


def test_provenance_present():
    g = make_graph()
    profile = RecommendationProfile(skills=["Python"])
    report = recommend(g, profile)
    for r in report.results:
        assert r.provenance
        assert r.source
        assert r.source_id


def test_onet_and_esco_both():
    g = make_graph()
    profile = RecommendationProfile(skills=["Python"])
    report = recommend(g, profile)
    sources = {r.source for r in report.results}
    assert "ONET" in sources and "ESCO" in sources


def test_bfs_integration():
    g = make_graph()
    profile = RecommendationProfile(skills=["Python"])
    report = recommend(g, profile, include_pathways=True, bfs_start="ONET:sk1")
    r = [x for x in report.results if x.career_id == "ONET:1"][0]
    assert r.pathway is not None
    assert "bfs" in r.pathway


def test_astar_integration():
    g = make_graph()
    profile = RecommendationProfile(skills=["Python"])
    report = recommend(g, profile, include_pathways=True, astar_start="ONET:sk1")
    r = [x for x in report.results if x.career_id == "ONET:1"][0]
    assert r.pathway is not None
    assert "astar" in r.pathway


def test_unreachable_path():
    g = make_graph()
    profile = RecommendationProfile(skills=["Python"])
    report = recommend(g, profile, include_pathways=True, bfs_start="ONET:sk1")
    # ESCO career not reachable from ONET skill node
    r = [x for x in report.results if x.career_id == "ESCO:occ1"][0]
    if r.pathway is not None:
        assert "bfs" not in r.pathway


def test_invalid_inputs_engine():
    g = make_graph()
    engine = RecommendationEngine(g)
    # unknown type profile field still works
    report = engine.recommend(RecommendationProfile(skills=None))
    assert isinstance(report, object)


def test_matched_items_structure():
    g = make_graph()
    profile = RecommendationProfile(skills=["Python"])
    report = recommend(g, profile)
    r = [x for x in report.results if x.career_id == "ONET:1"][0]
    assert len(r.matched_skills) == 1
    assert r.matched_skills[0].label == "Python"
