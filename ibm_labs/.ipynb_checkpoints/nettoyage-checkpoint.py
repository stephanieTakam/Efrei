"""Fonctions réutilisables de nettoyage pour le TP Bank Marketing."""

import numpy as np
import pandas as pd


def traiter_unknown(df, colonne="default", methode="imputation"):
    """Traite 'unknown' comme valeur manquante : imputation ou suppression."""
    resultat = df.copy()
    resultat[colonne] = resultat[colonne].replace("unknown", np.nan)
    if methode == "suppression":
        return resultat.dropna(subset=[colonne]).copy()
    if methode == "imputation":
        mode = resultat[colonne].mode(dropna=True)
        if mode.empty:
            raise ValueError(f"Impossible d'imputer {colonne} : aucune modalité connue.")
        return resultat.assign(**{colonne: resultat[colonne].fillna(mode.iloc[0])})
    if methode == "conservation":
        return resultat.assign(**{colonne: resultat[colonne].fillna("unknown")})
    raise ValueError("methode doit être 'suppression', 'imputation' ou 'conservation'.")


def supprimer_doublons(df):
    """Supprime uniquement les lignes entièrement identiques."""
    return df.drop_duplicates().copy()


def supprimer_outliers_iqr(df, colonne="duration", facteur=1.5):
    """Supprime les lignes hors des bornes IQR calculées sur le DataFrame."""
    q1, q3 = df[colonne].quantile([0.25, 0.75])
    iqr = q3 - q1
    borne_inf, borne_sup = q1 - facteur * iqr, q3 + facteur * iqr
    return df.loc[df[colonne].between(borne_inf, borne_sup)].copy()


def winsoriser(df, colonne="duration", quantile_inf=0.01, quantile_sup=0.99):
    """Plafonne les valeurs aux quantiles indiqués sans supprimer de lignes."""
    if not 0 <= quantile_inf < quantile_sup <= 1:
        raise ValueError("Les quantiles doivent vérifier 0 <= inf < sup <= 1.")
    resultat = df.copy()
    borne_inf, borne_sup = resultat[colonne].quantile([quantile_inf, quantile_sup])
    resultat[colonne] = resultat[colonne].clip(lower=borne_inf, upper=borne_sup)
    return resultat


def nettoyer_bank_marketing(df, methode_unknown="imputation", methode_outliers="winsorisation"):
    """Enchaîne les nettoyages retenus pour une analyse descriptive."""
    resultat = supprimer_doublons(df)
    resultat = traiter_unknown(resultat, methode=methode_unknown)
    if methode_outliers == "winsorisation":
        resultat = winsoriser(resultat)
    elif methode_outliers == "suppression":
        resultat = supprimer_outliers_iqr(resultat)
    elif methode_outliers != "aucune":
        raise ValueError("methode_outliers doit être 'winsorisation', 'suppression' ou 'aucune'.")
    return resultat
