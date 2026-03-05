process MOD_GPNSTAR {
    tag "$file(params.input_tsv).baseName"
    publishDir { params.publish_by_step ? "$params.outdir/gpnstar" : params.outdir }, mode: 'copy', overwrite: true
    conda "$projectDir/envs/gpnstar.yml"

    input:
    path INPUT_TSV
    val OUTDIR

    output:
    tuple val('gpnstar'), path('gpnstar.tsv') into OUT

    script:
    """
    python3 \
      $projectDir/bin/gpnstar_embed.py \
      --input $INPUT_TSV \
      --output gpnstar.tsv \
      --model ${params.gpnstar_model} \
      ${params.gpnstar_windows ? '--windows_dir ' + params.gpnstar_windows : ''} \
      --require_windows
    """
}
