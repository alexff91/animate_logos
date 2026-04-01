"""Tests for the genetic algorithm module."""
import pytest
import torch
import numpy as np
import copy

from src.models.genetic_algorithm import (
    init_weights,
    create_random_agents,
    create_animation_vector,
    prepare_sm_input,
    crossover,
    mutate,
)
from src.models.animation_prediction import AnimationPredictor
from src.models import config


class TestInitWeights:
    """Tests for weight initialization."""

    def test_weights_are_initialized(self):
        agent = AnimationPredictor()
        original_weights = [p.clone() for p in agent.parameters()]
        init_weights(agent)
        new_weights = list(agent.parameters())
        # At least one weight should differ after re-initialization
        any_different = any(
            not torch.equal(o, n) for o, n in zip(original_weights, new_weights)
        )
        assert any_different


class TestCreateRandomAgents:
    """Tests for random agent creation."""

    def test_creates_correct_number(self):
        agents = create_random_agents(5)
        assert len(agents) == 5

    def test_creates_animation_predictors(self):
        agents = create_random_agents(3)
        for agent in agents:
            assert isinstance(agent, AnimationPredictor)

    def test_agents_have_no_grad(self):
        agents = create_random_agents(2)
        for agent in agents:
            for param in agent.parameters():
                assert param.requires_grad is False

    def test_agents_are_different(self):
        agents = create_random_agents(2)
        params_0 = list(agents[0].parameters())
        params_1 = list(agents[1].parameters())
        any_different = any(
            not torch.equal(p0, p1) for p0, p1 in zip(params_0, params_1)
        )
        assert any_different

    def test_zero_agents(self):
        agents = create_random_agents(0)
        assert len(agents) == 0


class TestCreateAnimationVector:
    """Tests for animation vector creation."""

    def test_translate_type(self):
        # translate: output[0] = 1, indices 8,9,10,11 should be zeroed
        pred = np.array([1, 0, 0, 0, 0, 0, 0.5, 0.3, 0.7, 0.2, 0.4, 0.6], dtype=float)
        result = create_animation_vector(pred)
        assert result[8] == 0
        assert result[9] == 0
        assert result[10] == 0
        assert result[11] == 0
        # translate params (6,7) should remain
        assert result[6] == 0.5
        assert result[7] == 0.3

    def test_scale_type(self):
        # scale: output[1] = 1, indices 6,7,9,10,11 should be zeroed
        pred = np.array([0, 1, 0, 0, 0, 0, 0.5, 0.3, 0.7, 0.2, 0.4, 0.6], dtype=float)
        result = create_animation_vector(pred)
        assert result[6] == 0
        assert result[7] == 0
        assert result[9] == 0
        assert result[10] == 0
        assert result[11] == 0
        assert result[8] == 0.7  # scale param preserved

    def test_rotate_type(self):
        # rotate: output[2] = 1, indices 6,7,8,10,11 should be zeroed
        pred = np.array([0, 0, 1, 0, 0, 0, 0.5, 0.3, 0.7, 0.2, 0.4, 0.6], dtype=float)
        result = create_animation_vector(pred)
        assert result[6] == 0
        assert result[7] == 0
        assert result[8] == 0
        assert result[10] == 0
        assert result[11] == 0
        assert result[9] == 0.2  # rotate param preserved

    def test_skew_type(self):
        # skew: output[3] = 1, indices 6,7,8,9 should be zeroed
        pred = np.array([0, 0, 0, 1, 0, 0, 0.5, 0.3, 0.7, 0.2, 0.4, 0.6], dtype=float)
        result = create_animation_vector(pred)
        assert result[6] == 0
        assert result[7] == 0
        assert result[8] == 0
        assert result[9] == 0
        # skew params (10, 11) should remain
        assert result[10] == 0.4
        assert result[11] == 0.6

    def test_fill_type(self):
        # fill: output[4] = 1, indices 6,7,8,9,10,11 should all be zeroed
        pred = np.array([0, 0, 0, 0, 1, 0, 0.5, 0.3, 0.7, 0.2, 0.4, 0.6], dtype=float)
        result = create_animation_vector(pred)
        for i in range(6, 12):
            assert result[i] == 0

    def test_opacity_type(self):
        # opacity: output[5] = 1, indices 6,7,8,9,10,11 should all be zeroed
        pred = np.array([0, 0, 0, 0, 0, 1, 0.5, 0.3, 0.7, 0.2, 0.4, 0.6], dtype=float)
        result = create_animation_vector(pred)
        for i in range(6, 12):
            assert result[i] == 0

    def test_custom_replacement_value(self):
        pred = np.array([1, 0, 0, 0, 0, 0, 0.5, 0.3, 0.7, 0.2, 0.4, 0.6], dtype=float)
        result = create_animation_vector(pred, value=-1)
        assert result[8] == -1
        assert result[9] == -1


class TestCrossover:
    """Tests for genetic crossover."""

    def test_crossover_produces_correct_count(self):
        agents = create_random_agents(4)
        total = 10
        result = crossover(agents, total)
        assert len(result) == total

    def test_crossover_preserves_parents(self):
        agents = create_random_agents(4)
        parent_params = [list(a.parameters())[0].clone() for a in agents]
        crossover(agents, 10)
        # First 4 should still be the original parents
        for i in range(4):
            assert torch.equal(parent_params[i], list(agents[i].parameters())[0])

    def test_children_are_animation_predictors(self):
        agents = create_random_agents(2)
        result = crossover(agents, 6)
        for agent in result:
            assert isinstance(agent, AnimationPredictor)


class TestMutate:
    """Tests for mutation."""

    def test_mutated_agent_differs(self):
        agent = AnimationPredictor()
        init_weights(agent)
        mutated = mutate(agent)
        params_orig = list(agent.parameters())
        params_mut = list(mutated.parameters())
        any_different = any(
            not torch.equal(o, m) for o, m in zip(params_orig, params_mut)
        )
        assert any_different

    def test_original_unchanged_after_mutation(self):
        agent = AnimationPredictor()
        init_weights(agent)
        original_params = [p.clone() for p in agent.parameters()]
        _ = mutate(agent)
        for orig, current in zip(original_params, agent.parameters()):
            assert torch.equal(orig, current)

    def test_mutation_power_zero(self):
        agent = AnimationPredictor()
        init_weights(agent)
        mutated = mutate(agent, mutation_power=0.0)
        for orig, mut in zip(agent.parameters(), mutated.parameters()):
            assert torch.allclose(orig.float(), mut.float(), atol=1e-6)

    def test_mutated_is_animation_predictor(self):
        agent = AnimationPredictor()
        mutated = mutate(agent)
        assert isinstance(mutated, AnimationPredictor)
