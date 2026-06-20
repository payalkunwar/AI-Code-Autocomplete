async function getSuggestion(){

    let code = document.getElementById("code").value;

    let response = await fetch("/predict",{
        method:"POST",
        headers:{
            "Content-Type":"application/json"
        },
        body:JSON.stringify({
            code:code
        })
    });

    let data = await response.json();

    document.getElementById("result").innerText =
        data.suggestion;
}