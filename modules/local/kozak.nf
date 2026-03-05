process KOZAK {
    tag "$file(params.input_tsv).baseName"
    publishDir { params.publish_by_step ? "$params.outdir/kozak" : params.outdir }, mode: 'copy', overwrite: true
    conda "$projectDir/envs/base.yml"

    input:
    path INPUT_TSV
    val OUTDIR

    output:
    tuple val('kozak'), path('kozak.tsv') into OUT

    script:
    """
    kozak.py \
      --input $INPUT_TSV \
      --output kozak.tsv
    """
}
