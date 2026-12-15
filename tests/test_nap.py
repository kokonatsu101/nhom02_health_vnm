"""Kiem thu nap_du_lieu: doc du hai nguon, khong loc, khong ghi tep."""

import pandas as pd
import pytest


def test_nap_du_lieu_thuong(api, kho_raw):
    """Noi du ban ghi hai nguon va gan cot nguon."""
    gbd = pd.read_csv(kho_raw / "gbd.csv")
    who = pd.read_csv(kho_raw / "who.csv")

    bang = api.nap_du_lieu(kho_raw)

    assert len(bang) == len(gbd) + len(who)
    assert bang["nguon"].value_counts().to_dict() == {
        "gbd": len(gbd),
        "who": len(who),
    }


def test_nap_du_lieu_khong_loc_va_khong_loai_trung(api, kho_raw):
    """Giu dong ngoai pham vi (1990) va ban sao; loc/loai trung o buoc sau."""
    bang = api.nap_du_lieu(kho_raw)
    gbd = bang.loc[bang["nguon"].eq("gbd")]

    assert gbd["nam"].astype(str).eq("1990").any()
    assert gbd.duplicated().any()


def test_nap_du_lieu_doi_ten_cot_theo_cau_hinh(api, kho_raw):
    """Ten cot goc duoc doi sang ten trong doi_ten_cot."""
    bang = api.nap_du_lieu(kho_raw)

    assert {"nam", "gioi_tinh", "gia_tri_gbd", "ma_chi_so_who"} <= set(bang.columns)
    assert "val" not in bang.columns


def test_nap_du_lieu_khong_ghi_tep(api, kho_raw):
    """nap_du_lieu khong tao hay sua tep nao."""
    truoc = {p: p.stat().st_mtime_ns for p in kho_raw.parent.parent.rglob("*")}

    api.nap_du_lieu(kho_raw)

    sau = {p: p.stat().st_mtime_ns for p in kho_raw.parent.parent.rglob("*")}
    assert sau == truoc


def test_nap_du_lieu_thu_muc_khong_ton_tai(api, loi, tmp_path):
    """Duong dan khong ton tai phai bao NguonDuLieuError."""
    with pytest.raises(loi.NguonDuLieuError):
        api.nap_du_lieu(tmp_path / "khong_co")


def test_nap_du_lieu_bang_rong(api, loi, kho_raw):
    """Tep chi co dong tieu de phai bao BangRongError."""
    tep = kho_raw / "who.csv"
    tieu_de = tep.read_text(encoding="utf-8").splitlines()[0]
    tep.write_text(tieu_de + "\n", encoding="utf-8")

    with pytest.raises(loi.BangRongError):
        api.nap_du_lieu(kho_raw)


def test_nap_du_lieu_thieu_cot(api, loi, kho_raw):
    """Thieu cot bat buoc (year) phai bao ThieuCotError."""
    tep = kho_raw / "gbd.csv"
    pd.read_csv(tep).drop(columns="year").to_csv(tep, index=False)

    with pytest.raises(loi.ThieuCotError):
        api.nap_du_lieu(kho_raw)


def test_nap_du_lieu_cot_toan_thieu(api, loi, kho_raw):
    """Cot bat buoc toan gia tri thieu phai bao CotRongError."""
    tep = kho_raw / "gbd.csv"
    bang = pd.read_csv(tep)
    bang["val"] = ""
    bang.to_csv(tep, index=False)

    with pytest.raises(loi.CotRongError):
        api.nap_du_lieu(kho_raw)


def test_nap_du_lieu_mot_tep_nhan_dien_nguon(api, kho_raw):
    """Truyen mot tep CSV thi nap dung nguon theo ten cot."""
    who = pd.read_csv(kho_raw / "who.csv")

    bang = api.nap_du_lieu(kho_raw / "who.csv")

    assert len(bang) == len(who)
    assert bang["nguon"].eq("who").all()


def test_nap_du_lieu_tep_khong_khop_nguon(api, loi, kho_raw):
    """Tep CSV co cot khong khop nguon nao phai bao NguonDuLieuError."""
    tep = kho_raw / "la.csv"
    tep.write_text("a,b\n1,2\n", encoding="utf-8")

    with pytest.raises(loi.NguonDuLieuError):
        api.nap_du_lieu(tep)
