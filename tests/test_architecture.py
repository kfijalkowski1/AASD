from pathlib import Path

import pytest
from pytestarch import (
    EvaluableArchitecture,
    LayeredArchitecture,
    LayerRule,
    get_evaluable_architecture,
)

BACKEND_ROOT = Path(__file__).resolve().parent.parent / "backend"

ARCHITECTURE = (
    LayeredArchitecture()
    .layer("domain")
    .containing_modules(["backend.domain"])
    .layer("application")
    .containing_modules(["backend.application"])
    .layer("infrastructure")
    .containing_modules(["backend.infrastructure"])
)


@pytest.fixture(scope="module")
def evaluable() -> EvaluableArchitecture:
    return get_evaluable_architecture(BACKEND_ROOT, BACKEND_ROOT)


def test_domain_does_not_import_application_or_infrastructure(
    evaluable: EvaluableArchitecture,
) -> None:
    (
        LayerRule()
        .based_on(ARCHITECTURE)
        .layers_that()
        .are_named("domain")
        .should_not()
        .access_layers_that()
        .are_named(["application", "infrastructure"])
        .assert_applies(evaluable)
    )


def test_application_does_not_import_infrastructure(
    evaluable: EvaluableArchitecture,
) -> None:
    (
        LayerRule()
        .based_on(ARCHITECTURE)
        .layers_that()
        .are_named("application")
        .should_not()
        .access_layers_that()
        .are_named("infrastructure")
        .assert_applies(evaluable)
    )


def test_infrastructure_is_not_imported_by_other_layers(
    evaluable: EvaluableArchitecture,
) -> None:
    (
        LayerRule()
        .based_on(ARCHITECTURE)
        .layers_that()
        .are_named("infrastructure")
        .should_not()
        .be_accessed_by_layers_that()
        .are_named(["domain", "application"])
        .assert_applies(evaluable)
    )
