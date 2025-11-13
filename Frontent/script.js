document.getElementById("run").onclick = async () => {
  const seq1File = document.getElementById("seq1").files[0];
  const seq2File = document.getElementById("seq2").files[0];

  if (!seq1File || !seq2File) {
    alert("Please upload both sequence files");
    return;
  }

  const seq1Path = "../data/" + seq1File.name;
  const seq2Path = "../data/" + seq2File.name;

  // Use Python to run both versions
  const result = await fetch("http://localhost:5000/run?seq1=" + seq1File.name + "&seq2=" + seq2File.name);
  const data = await result.json();

  document.getElementById("serial").innerText = data.serial;
  document.getElementById("parallel").innerText = data.parallel;
};