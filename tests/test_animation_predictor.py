"""Tests for the AnimationPredictor neural network model."""
import pytest
import torch
import numpy as np

from src.models.animation_prediction import AnimationPredictor
from src.models import config


class TestAnimationPredictorInit:
    """Tests for AnimationPredictor initialization."""

    def test_default_init(self):
        model = AnimationPredictor()
        assert model.input_size == config.a_input_size
        assert model.hidden_sizes == config.a_hidden_sizes
        assert model.out_sizes == config.a_out_sizes

    def test_custom_init(self):
        model = AnimationPredictor(input_size=10, hidden_sizes=[8, 12], out_sizes=[3, 4])
        assert model.input_size == 10
        assert model.hidden_sizes == [8, 12]
        assert model.out_sizes == [3, 4]

    def test_hidden_layer_dimensions(self):
        model = AnimationPredictor()
        assert model.hidden_1.in_features == config.a_input_size
        assert model.hidden_1.out_features == config.a_hidden_sizes[0]
        assert model.hidden_2.in_features == config.a_input_size + config.a_out_sizes[0]
        assert model.hidden_2.out_features == config.a_hidden_sizes[1]

    def test_output_layer_dimensions(self):
        model = AnimationPredictor()
        assert model.out_1.in_features == config.a_hidden_sizes[0]
        assert model.out_1.out_features == config.a_out_sizes[0]
        assert model.out_2.in_features == config.a_hidden_sizes[1]
        assert model.out_2.out_features == config.a_out_sizes[1]


class TestAnimationPredictorForward:
    """Tests for AnimationPredictor forward pass."""

    def test_output_shape_single_input(self):
        model = AnimationPredictor()
        x = torch.randn(1, config.a_input_size)
        output = model(x)
        assert output.shape == (1, config.dim_animation_vector)

    def test_output_shape_batch_input(self):
        model = AnimationPredictor()
        batch_size = 5
        x = torch.randn(batch_size, config.a_input_size)
        output = model(x)
        assert output.shape == (batch_size, config.dim_animation_vector)

    def test_animation_type_is_one_hot(self):
        model = AnimationPredictor()
        x = torch.randn(3, config.a_input_size)
        output = model(x)
        # First 6 values should be one-hot encoded
        type_outputs = output[:, :config.dim_animation_types]
        for row in type_outputs:
            assert row.sum().item() == 1.0
            assert all(v in [0, 1] for v in row.tolist())

    def test_animation_params_in_range(self):
        model = AnimationPredictor()
        x = torch.randn(3, config.a_input_size)
        output = model(x)
        # Last 6 values should be between 0 and 1 (sigmoid output)
        param_outputs = output[:, config.dim_animation_types:]
        assert (param_outputs >= 0).all()
        assert (param_outputs <= 1).all()

    def test_deterministic_output(self):
        model = AnimationPredictor()
        model.eval()
        x = torch.randn(1, config.a_input_size)
        out1 = model(x)
        out2 = model(x)
        assert torch.equal(out1, out2)

    def test_output_is_12_dimensional(self):
        model = AnimationPredictor()
        x = torch.randn(1, config.a_input_size)
        output = model(x)
        assert output.shape[1] == 12  # 6 types + 6 params
