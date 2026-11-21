import unittest
from unittest.mock import patch

import sync_projects


def make_repository(name, **overrides):
    return {
        "name": name,
        "owner": {"login": sync_projects.OWNER},
        "visibility": "public",
        "private": False,
        "fork": False,
        "created_at": "2026-11-20T12:00:00Z",
        **overrides,
    }


class ListPublicRepositoriesTests(unittest.TestCase):
    def test_includes_forks_and_previously_excluded_names(self):
        repositories = [
            make_repository("original-project"),
            make_repository("forked-project", fork=True),
            make_repository("Deming"),
        ]

        with patch.object(sync_projects, "github_get", return_value=repositories):
            result = sync_projects.list_public_repositories()

        self.assertCountEqual(
            [repository["name"] for repository in result],
            ["original-project", "forked-project", "Deming"],
        )

    def test_excludes_nonpublic_repositories_and_other_owners(self):
        private_repository = make_repository("private-by-flag", private=True)
        private_repository.pop("visibility")
        repositories = [
            make_repository("public-project"),
            make_repository("private-project", visibility="private", private=True),
            private_repository,
            make_repository("internal-project", visibility="internal"),
            make_repository("someone-elses-project", owner={"login": "another-owner"}),
        ]

        with patch.object(sync_projects, "github_get", return_value=repositories):
            result = sync_projects.list_public_repositories()

        self.assertEqual([repository["name"] for repository in result], ["public-project"])

    def test_includes_repositories_beyond_the_first_page(self):
        first_page = [make_repository(f"project-{index}") for index in range(100)]
        last_page = [make_repository("another-fork", fork=True)]

        with patch.object(sync_projects, "github_get", side_effect=[first_page, last_page]):
            result = sync_projects.list_public_repositories()

        self.assertCountEqual(
            [repository["name"] for repository in result],
            [repository["name"] for repository in first_page + last_page],
        )


if __name__ == "__main__":
    unittest.main()
