from pathlib import Path

from backend.services.vision import vit_extractor


def test_pretrained_vit_loader_uses_mmap_and_assign(monkeypatch, tmp_path):
    cache_dir = tmp_path / "torch-cache"
    monkeypatch.setattr(vit_extractor.torch.hub, "get_dir", lambda: str(cache_dir))

    downloaded = {}
    def fake_download(url, destination, hash_prefix=None, progress=True):
        downloaded.update(url=url, destination=destination, hash_prefix=hash_prefix)
        Path(destination).write_bytes(b"checkpoint")

    monkeypatch.setattr(vit_extractor.torch.hub, "download_url_to_file", fake_download)

    load_options = {}
    sentinel_state = {"weight": object()}
    def fake_torch_load(path, **kwargs):
        load_options.update(kwargs)
        assert Path(path).is_file()
        return sentinel_state

    monkeypatch.setattr(vit_extractor.torch, "load", fake_torch_load)

    class FakeModel:
        def load_state_dict(self, state_dict, strict, assign):
            assert state_dict is sentinel_state
            load_options.update(strict=strict, assign=assign)

    monkeypatch.setattr(vit_extractor, "vit_b_16", lambda weights=None: FakeModel())

    model = vit_extractor._load_pretrained_vit_memory_efficient()

    assert isinstance(model, FakeModel)
    assert downloaded["hash_prefix"] == "c867db91"
    assert load_options == {
        "map_location": "cpu",
        "mmap": True,
        "weights_only": True,
        "strict": True,
        "assign": True,
    }


def test_pretrained_vit_loader_reuses_cached_checkpoint(monkeypatch, tmp_path):
    cache_dir = tmp_path / "torch-cache"
    checkpoint_dir = cache_dir / "checkpoints"
    checkpoint_dir.mkdir(parents=True)
    filename = vit_extractor.ViT_B_16_Weights.DEFAULT.url.rsplit("/", 1)[-1]
    (checkpoint_dir / filename).write_bytes(b"cached")
    monkeypatch.setattr(vit_extractor.torch.hub, "get_dir", lambda: str(cache_dir))

    def unexpected_download(*args, **kwargs):
        raise AssertionError("A cached checkpoint must not be downloaded again")

    monkeypatch.setattr(vit_extractor.torch.hub, "download_url_to_file", unexpected_download)
    monkeypatch.setattr(vit_extractor.torch, "load", lambda *args, **kwargs: {})

    class FakeModel:
        def load_state_dict(self, state_dict, strict, assign):
            assert strict is True
            assert assign is True

    monkeypatch.setattr(vit_extractor, "vit_b_16", lambda weights=None: FakeModel())
    assert isinstance(vit_extractor._load_pretrained_vit_memory_efficient(), FakeModel)
