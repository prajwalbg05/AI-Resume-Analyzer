import unittest

from parser import extract_job_keywords, rule_based_ats_analysis


class AtsAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.job_description = (
            "Senior Python Engineer required. Requires Python, Docker, AWS, and SQL. "
            "5 years of experience and a Bachelor's degree are required."
        )
        self.resume = (
            "PYTHON engineer with 5 years of experience. Built Docker services "
            "on AWS and earned a Bachelor's degree."
        )

    def test_keywords_are_unique_case_insensitive_and_ignore_stop_words(self):
        keywords = extract_job_keywords("Python python PYTHON and the Docker")

        self.assertEqual(keywords, ["docker", "python"])

    def test_weighted_score_and_missing_terms_are_deterministic(self):
        result = rule_based_ats_analysis(self.resume, self.job_description)

        self.assertEqual(result["matched_skills"], ["aws", "docker", "python"])
        self.assertEqual(result["missing_skills"], ["sql"])
        self.assertIn("sql", result["missing_keywords"])
        self.assertEqual(result["skills_score"], 75)
        self.assertEqual(result["experience_score"], 100)
        self.assertEqual(result["education_score"], 100)
        self.assertEqual(
            result["overall_score"],
            round(
                0.40 * result["skills_score"]
                + 0.30 * result["keyword_score"]
                + 0.20 * result["experience_score"]
                + 0.10 * result["education_score"]
            ),
        )
        self.assertEqual(result, rule_based_ats_analysis(self.resume, self.job_description))


if __name__ == "__main__":
    unittest.main()
