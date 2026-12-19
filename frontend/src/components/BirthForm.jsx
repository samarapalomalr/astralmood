import { useState } from "react";
import CityInput from "./CityInput.jsx";

/** Formulário de nascimento reaproveitado no perfil e na sinastria. */
export default function BirthForm({ idPrefix, initial, submitLabel, busy, onSubmit }) {
  const [name, setName] = useState(initial?.name || "");
  const [date, setDate] = useState(initial?.date || "");
  const [time, setTime] = useState(initial?.time || "");
  const [noTime, setNoTime] = useState(initial ? !initial.time : false);
  const [city, setCity] = useState(initial?.lat != null ? {
    label: initial.city, lat: initial.lat, lon: initial.lon, timezone: initial.timezone,
  } : null);
  const [error, setError] = useState("");

  function submit(e) {
    e.preventDefault();
    if (!date) return setError("Informe a data de nascimento.");
    if (!noTime && !time) return setError("Informe a hora ou marque que não sabe.");
    if (!city) return setError("Escolha a cidade numa das sugestões da lista.");
    setError("");
    onSubmit({ name: name.trim(), date, time: noTime ? null : time, city: city.label,
      lat: city.lat, lon: city.lon, timezone: city.timezone });
  }

  return (
    <form className="birth" onSubmit={submit} noValidate>
      <label htmlFor={`${idPrefix}-name`}>Nome</label>
      <input id={`${idPrefix}-name`} value={name} maxLength={60} onChange={(e) => setName(e.target.value)}
        placeholder="Como a AstralMood chama você" />
      <div className="row">
        <div>
          <label htmlFor={`${idPrefix}-date`}>Data</label>
          <input id={`${idPrefix}-date`} type="date" value={date} min="1800-01-01" max="2100-12-31"
            onChange={(e) => setDate(e.target.value)} />
        </div>
        <div>
          <label htmlFor={`${idPrefix}-time`}>Hora</label>
          <input id={`${idPrefix}-time`} type="time" value={noTime ? "" : time} disabled={noTime}
            onChange={(e) => setTime(e.target.value)} />
        </div>
      </div>
      <label className="check">
        <input type="checkbox" checked={noTime} onChange={(e) => setNoTime(e.target.checked)} />
        Não sei a hora (sem ascendente e casas)
      </label>
      <label htmlFor={`${idPrefix}-city`}>Cidade de nascimento</label>
      <CityInput id={`${idPrefix}-city`} value={city} onChange={setCity} />
      {error && <p className="form-error" role="alert">{error}</p>}
      <button className="btn" disabled={busy}>{busy ? "Calculando…" : submitLabel}</button>
    </form>
  );
}
