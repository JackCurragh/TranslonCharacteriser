process MOD_GLM {
    tag "$file(params.input_tsv).baseName"
    publishDir { params.publish_by_step ? "$params.outdir/glm" : params.outdir }, mode: 'copy', overwrite: true
    conda "$projectDir/envs/glm.yml"

    input:
    path INPUT_TSV
    val OUTDIR

    output:
    tuple val('glm'), path('glm.tsv') into OUT

    script:
    """
    python3 \ 
      $projectDir/bin/glm_embed.py \
      --input $INPUT_TSV \
      --output glm.tsv
    """
}
