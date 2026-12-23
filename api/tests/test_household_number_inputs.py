"""The endpoint gives the model numbers and refuses other text."""

import policyengine_us
import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

import modal_app

REQUEST = {"is_married": True, "num_children": 2, "child_ages": "5,12", "earnings": 30_000}
# The baseline, Harris and Vance simulations get the same household.
HOUSEHOLDS = [modal_app.create_situation(True, [5, 12], 30_000)] * 3
OTHER_TEXT = ["abc", "12 apples", "1,200", "nan", ""]


@pytest.fixture
def given_to_the_model(monkeypatch):
    """The households the endpoint builds simulations from."""
    received = []

    class Simulation:
        default_tax_benefit_system_instance = (
            policyengine_us.Simulation.default_tax_benefit_system_instance
        )

        def __init__(self, situation, reform=None):
            received.append(situation)

        def calculate(self, variable, period):
            return [0]

    monkeypatch.setattr(policyengine_us, "Simulation", Simulation)
    return received


def get(**changes):
    """Send a request to the endpoint through a FastAPI route, as Modal does."""
    api = FastAPI()

    @api.get("/")
    def route(is_married: bool, num_children: int, child_ages: str, earnings: int):
        return modal_app.calculate.local(
            is_married, num_children, child_ages, earnings
        )

    client = TestClient(api, raise_server_exceptions=False)
    return client.get("/", params=REQUEST | changes)


def test_an_ordinary_request_is_unchanged(given_to_the_model):
    response = get()
    assert response.status_code == 200
    assert response.json() == {
        "baseline": 0,
        "harris": 0,
        "vance_non_refundable": 0,
        "vance_refundable": 10_000,
        "year": "2025",
    }
    assert given_to_the_model == HOUSEHOLDS


def test_no_child_ages_means_no_children(given_to_the_model):
    assert get(child_ages="").json()["vance_refundable"] == 0
    assert given_to_the_model == [modal_app.create_situation(True, [], 30_000)] * 3


@pytest.mark.parametrize("text", ["abc", "12 apples", "5,nan"])
def test_child_ages_must_be_whole_numbers(given_to_the_model, text):
    response = get(child_ages=text)
    assert response.status_code == 400
    assert response.json() == {
        "detail": "`child_ages` must be whole numbers separated by commas."
    }
    assert given_to_the_model == []


# FastAPI reads `earnings` as a whole number before the endpoint runs, so these
# call the endpoint itself.


def test_number_text_reaches_the_model_as_a_number(given_to_the_model):
    with_text = modal_app.calculate.local(True, 2, "5,12", "30000")
    assert given_to_the_model == HOUSEHOLDS
    assert with_text == modal_app.calculate.local(True, 2, "5,12", 30_000)


@pytest.mark.parametrize("text", OTHER_TEXT)
def test_other_text_is_refused_before_the_model(given_to_the_model, text):
    with pytest.raises(HTTPException) as error:
        modal_app.calculate.local(True, 2, "5,12", text)
    assert error.value.status_code == 400
    assert error.value.detail == (
        "Value at `people/adult/employment_income/2025` must be a number, "
        "but it is text."
    )
    assert given_to_the_model == []
