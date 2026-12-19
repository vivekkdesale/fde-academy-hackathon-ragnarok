// Raw 16 kHz mono PCM only. The output channel stays silent.
class DeskRecorder extends AudioWorkletProcessor {
  process(inputs) {
    const samples = inputs[0][0];
    if (!samples) return true;
    const bytes = new ArrayBuffer(samples.length * 2);
    const view = new DataView(bytes);
    for (let i = 0; i < samples.length; i++) {
      view.setInt16(i * 2, Math.max(-1, Math.min(1, samples[i])) * 32767, true);
    }
    this.port.postMessage(bytes, [bytes]);
    return true;
  }
}
registerProcessor("desk-recorder", DeskRecorder);
