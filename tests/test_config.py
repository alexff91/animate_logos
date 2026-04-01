"""Tests for model configuration."""
import pytest
import os

from src.models import config


class TestDimensionalConfig:
    """Tests for dimensional parameters."""

    def test_animation_vector_dimension(self):
        assert config.dim_animation_vector == config.dim_animation_types + config.dim_animation_parameters

    def test_animation_types_is_6(self):
        assert config.dim_animation_types == 6

    def test_animation_parameters_is_6(self):
        assert config.dim_animation_parameters == 6

    def test_n_paths_is_8(self):
        assert config.n_paths == 8

    def test_path_vector_dim_is_26(self):
        assert config.dim_path_vectors == 26


class TestModelPaths:
    """Tests for model file paths."""

    def test_m1_path_exists(self):
        assert os.path.exists(config.m1_path), f"Model file not found: {config.m1_path}"

    def test_ap_state_dict_path_exists(self):
        assert os.path.exists(config.ap_state_dict_path), f"Model file not found: {config.ap_state_dict_path}"

    def test_pca_path_exists(self):
        assert os.path.exists(config.pca_path), f"Model file not found: {config.pca_path}"

    def test_scaler_path_exists(self):
        assert os.path.exists(config.scaler_path), f"Model file not found: {config.scaler_path}"

    def test_sm_fnn_path_exists(self):
        assert os.path.exists(config.sm_fnn_path), f"Model file not found: {config.sm_fnn_path}"


class TestFeatureConfig:
    """Tests for feature configuration."""

    def test_m1_features_count(self):
        # 10 embeddings + 3 fill + 6 svg/diff fill + 4 spatial + 1 nr_paths = 24
        assert len(config.m1_features) == 24

    def test_sm_features_count(self):
        # 10 emb + 3 fill + 3 svg_fill + 3 diff_fill + 4 spatial + 2 anim_pos + 1 nr_paths = 26
        assert len(config.sm_features) == 26

    def test_m1_features_include_embeddings(self):
        for i in range(10):
            assert f'emb_{i}' in config.m1_features

    def test_sm_features_include_embeddings(self):
        for i in range(10):
            assert f'emb_{i}' in config.sm_features

    def test_a_input_size_matches_sm_features(self):
        assert config.a_input_size == len(config.sm_features)


class TestHyperparameters:
    """Tests for hyperparameter configuration."""

    def test_mutation_power_positive(self):
        assert config.mutation_power > 0

    def test_mutation_power_reasonable(self):
        assert config.mutation_power <= 1.0

    def test_hidden_sizes_are_lists(self):
        assert isinstance(config.a_hidden_sizes, list)
        assert isinstance(config.s_hidden_sizes, list)

    def test_hidden_sizes_have_correct_length(self):
        assert len(config.a_hidden_sizes) == 2
        assert len(config.s_hidden_sizes) == 2
