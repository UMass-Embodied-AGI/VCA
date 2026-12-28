<div align="center">

# VCA: Video Curious Agent for Long Video Understanding

Zeyuan Yang<sup>*</sup>, Delin Chen<sup>*</sup>, Xueyang Yu, Maohao Shen, Chuang Gan

**ICCV 2025**

[![Paper PDF](https://img.shields.io/badge/Paper-PDF-red?style=flat&logo=arXiv&logoColor=white)](https://arxiv.org/pdf/2412.10471)
[![arXiv](https://img.shields.io/badge/arXiv-2412.10471-B31B1B?style=flat)](https://arxiv.org/abs/2412.10471)

</div>

<p align="center">
  <img src="./asset/teaser.png" width="100%" alt="VCA scores video segments, explores one in more detail and keeps relevant frames in memory.">
</p>

## Installation

```shell
conda create -n vca python=3.11 -y
conda activate vca
python -m pip install -r requirements.txt
```

## VCA

**Video Curious Agent (VCA)** answers questions about long videos by choosing
which segment to inspect next and keeping relevant frames in memory.

Set `OPENAI_API_KEY` for OpenAI. For Azure OpenAI, set `AZURE_OPENAI_ENDPOINT`,
`AZURE_OPENAI_API_KEY` and `OPENAI_API_VERSION`, and use your deployment name as `--model`.

```shell
python -m vca.run_vca --dataset EgoSchema --data_root EGO_ROOT --model gpt-4o
python -m vca.run_vca --dataset LVBench --data_root LV_ROOT --model gpt-4o
```

- `EGO_ROOT` contains `questions.json`, `subset_answers.json` and `subset_videos/<q_uid>.mp4`.
- `LV_ROOT` contains `data/video_info.meta.jsonl`, `scripts/*.json` and `<video_name>.mp4`.

Per-question answers and scores are saved to `vca_out/<dataset>.jsonl`.

## Citation

```bibtex
@inproceedings{yang2025vca,
  title     = {{VCA}: Video Curious Agent for Long Video Understanding},
  author    = {Yang, Zeyuan and Chen, Delin and Yu, Xueyang and Shen, Maohao and Gan, Chuang},
  booktitle = {Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV)},
  year      = {2025}
}
```

## License

Licensed under MIT. See [LICENSE](./LICENSE).
