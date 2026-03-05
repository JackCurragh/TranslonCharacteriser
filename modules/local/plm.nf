process MOD_PLM {
    tag "$file(params.input_tsv).baseName"
    publishDir { params.publish_by_step ? "$params.outdir/plm" : params.outdir }, mode: 'copy', overwrite: true
    conda "$projectDir/envs/plm.yml"

    input:
    path INPUT_TSV
    val OUTDIR

    output:
    tuple val('plm'), path('plm.tsv') into OUT

    script:
    """
    python3 \ 
      $projectDir/bin/plm_embed.py \
      --input $INPUT_TSV \
      --output plm.tsv
    """
}
